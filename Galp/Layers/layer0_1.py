from __future__ import annotations

import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pvlib

DATA_DIR = Path("data/ictio_alcazar2")
DERIVED_DIR = DATA_DIR / "derived"
TMP_DIR = DATA_DIR / "duckdb_tmp"
FULL_GLOB = (DERIVED_DIR / "tracker_5min_full" / "**" / "*.parquet").as_posix()
OUT_DIR = DERIVED_DIR / "layer1_readings"

for folder in (TMP_DIR, OUT_DIR):
    folder.mkdir(parents=True, exist_ok=True)

# Fixed settings from the notebook handover.
POS_LIMIT = 50
GHI_NIGHT = 5
MOVE_DEG = 0.5
SPIKE_DEG = 5
MAX_REAL_MOVE = 50
MAX_ANGLE = 50

# These are intentionally left to be decided from plots before the full run.
STUCK_HOURS = None
NORMAL_TOL = None


def q(con: duckdb.DuckDBPyConnection, sql: str) -> pd.DataFrame:
    return con.sql(sql).df()


def ensure_connection() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.execute(f"SET temp_directory = '{TMP_DIR.as_posix()}'")
    con.execute("SET preserve_insertion_order = false")
    con.execute("SET TimeZone = 'UTC'")

    for name in ("dim_site", "dim_trackers"):
        path = (DATA_DIR / "dimensions" / name / "**" / "*.parquet").as_posix()
        con.execute(f"CREATE OR REPLACE VIEW {name} AS SELECT * FROM read_parquet('{path}')")

    con.execute(f"CREATE OR REPLACE VIEW full5 AS SELECT * FROM read_parquet('{FULL_GLOB}', hive_partitioning = true)")
    return con


def build_solar_table(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    trk = q(con, "SELECT latitude, longitude FROM dim_trackers")
    site = pvlib.location.Location(trk["latitude"].mean(), trk["longitude"].mean(), tz="UTC")
    times = pd.date_range("2026-01-01", "2026-09-01", freq="5min", tz="UTC", inclusive="left")
    sun = site.get_solarposition(times)
    solar_df = pd.DataFrame(
        {
            "timestamp_utc": times.tz_localize(None),
            "elev": sun["apparent_elevation"].to_numpy(),
            "zenith": sun["apparent_zenith"].to_numpy(),
            "azimuth": sun["azimuth"].to_numpy(),
        }
    )
    con.register("solar_df", solar_df)
    con.execute("CREATE OR REPLACE TABLE solar AS SELECT * FROM solar_df")
    return solar_df


def build_sql(steps: dict[str, str], source_sql: str) -> str:
    ctes = [f"x0 AS ({source_sql})"]
    for index, step in enumerate(steps.values(), start=1):
        ctes.append(f"x{index} AS (" + step.replace("__SRC__", f"x{index - 1}") + ")")
    return "WITH " + ",\n".join(ctes) + f"\nSELECT * FROM x{len(steps)}"


def add_step(con: duckdb.DuckDBPyConnection, steps: dict[str, str], name: str, sql: str) -> None:
    steps[name] = sql
    con.execute("CREATE OR REPLACE TABLE s AS " + build_sql(steps, "SELECT * FROM s0"))


def fit_geometry(con: duckdb.DuckDBPyConnection) -> dict:
    ref = q(
        con,
        """
        SELECT timestamp_utc, median(ps) AS setpoint_median
        FROM s
        WHERE (auto IS NOT NULL AND CAST(auto AS INTEGER) = 1 AND CAST(manual AS INTEGER) = 0
            AND CAST(cleaning_position AS INTEGER) = 0 AND CAST(limpieza AS INTEGER) = 0
            AND CAST(nieve AS INTEGER) = 0 AND CAST(viento AS INTEGER) = 0)
            AND is_day AND ps IS NOT NULL
        GROUP BY 1
        """,
    ).merge(q(con, "SELECT timestamp_utc, zenith, azimuth, elev FROM solar"), on="timestamp_utc")
    ref = ref[ref["elev"] > 0].sort_values("timestamp_utc").reset_index(drop=True)

    results = []
    for axis_azimuth in (0, 180):
        for gcr in (0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6):
            for backtrack in (True, False):
                angle = pvlib.tracking.singleaxis(
                    ref["zenith"],
                    ref["azimuth"],
                    axis_tilt=0,
                    axis_azimuth=axis_azimuth,
                    max_angle=MAX_ANGLE,
                    backtrack=backtrack,
                    gcr=gcr,
                )["tracker_theta"]
                err = (ref["setpoint_median"] - angle).abs()
                results.append(
                    {
                        "axis_azimuth": axis_azimuth,
                        "gcr": gcr,
                        "backtrack": backtrack,
                        "median_abs_error": err.median(),
                        "p90_abs_error": err.quantile(0.9),
                    }
                )

    fit = pd.DataFrame(results).sort_values("median_abs_error").reset_index(drop=True)
    return fit.iloc[0].to_dict()


def astro_angle(zenith: pd.Series, azimuth: pd.Series, best: dict) -> pd.Series:
    return pvlib.tracking.singleaxis(
        zenith,
        azimuth,
        axis_tilt=0,
        axis_azimuth=int(best["axis_azimuth"]),
        max_angle=MAX_ANGLE,
        backtrack=bool(best["backtrack"]),
        gcr=float(best["gcr"]),
    )["tracker_theta"]


def build_sample_steps(con: duckdb.DuckDBPyConnection, n_sample: int = 100) -> tuple[dict[str, str], dict]:
    con.execute("SELECT setseed(0.42)")
    ids = q(con, f"SELECT tracker_id FROM dim_trackers ORDER BY random() LIMIT {n_sample}")["tracker_id"]
    ids_sql = ", ".join(f"'{t}'" for t in ids)
    con.execute(
        f"CREATE OR REPLACE TABLE s0 AS SELECT tracker_id, ncu_id, timestamp_utc, battery_raw, position_actual, "
        f"position_setpoint, position_deviation, ghi, gti, ws, auto, manual, cleaning_position, limpieza, "
        f"nieve, viento FROM full5 WHERE tracker_id IN ({ids_sql})"
    )
    con.execute("CREATE OR REPLACE TABLE s AS SELECT * FROM s0")

    steps: dict[str, str] = {}
    local = f"((timestamp_utc AT TIME ZONE 'UTC') AT TIME ZONE '{q(con, 'SELECT timezone FROM dim_site').iloc[0, 0]}')"

    add_step(con, steps, "time", f"""
        SELECT *,
               {local} AS t_loc,
               CAST({local} AS DATE) AS day,
               CAST({local} + INTERVAL 12 HOUR AS DATE) AS night_date
        FROM __SRC__
    """)
    add_step(con, steps, "sun", """
        SELECT x.*, so.elev
        FROM __SRC__ x
        LEFT JOIN solar so USING (timestamp_utc)
    """)
    add_step(con, steps, "valid_positions", f"""
        SELECT *,
               CASE WHEN ABS(position_actual) <= {POS_LIMIT} THEN position_actual END AS pa,
               CASE WHEN ABS(position_setpoint) <= {POS_LIMIT} THEN position_setpoint END AS ps
        FROM __SRC__
    """)
    add_step(con, steps, "changes", """
        SELECT *,
               CASE WHEN date_diff('minute', LAG(timestamp_utc) OVER w, timestamp_utc) = 5
                    THEN battery_raw - LAG(battery_raw) OVER w END AS d_batt,
               CASE WHEN date_diff('minute', LAG(timestamp_utc) OVER w, timestamp_utc) = 5
                    THEN pa - LAG(pa) OVER w END AS d_pos,
               CASE WHEN date_diff('minute', LAG(timestamp_utc) OVER w, timestamp_utc) = 5
                    THEN ps - LAG(ps) OVER w END AS d_set,
               CASE WHEN date_diff('minute', timestamp_utc, LEAD(timestamp_utc) OVER w) = 5
                    THEN LEAD(pa) OVER w - pa END AS d_pos_next
        FROM __SRC__
        WINDOW w AS (PARTITION BY tracker_id ORDER BY timestamp_utc)
    """)
    add_step(con, steps, "day_night", f"""
        SELECT *, ghi < {GHI_NIGHT} AS is_night, ghi >= {GHI_NIGHT} AS is_day
        FROM __SRC__
    """)
    add_step(con, steps, "spike", f"""
        SELECT *,
               COALESCE(
                   (ABS(d_pos) > {SPIKE_DEG}
                    AND ABS(d_pos + d_pos_next) < ABS(d_pos) / 2
                    AND (d_set IS NULL OR ABS(d_set) < {MOVE_DEG}))
                   OR ABS(d_pos) > {MAX_REAL_MOVE},
                   FALSE
               ) AS spike
        FROM __SRC__
    """)
    add_step(con, steps, "moved_dev", f"""
        SELECT *,
               CASE WHEN d_pos IS NULL THEN NULL ELSE ABS(d_pos) > {MOVE_DEG} AND NOT spike END AS moved,
               CASE WHEN spike OR pa IS NULL OR ps IS NULL THEN NULL ELSE position_deviation END AS dev_clean
        FROM __SRC__
    """)
    add_step(con, steps, "runs", """
        SELECT *,
               SUM(CASE WHEN d_batt = 0 THEN 0 ELSE 1 END) OVER (
                   PARTITION BY tracker_id ORDER BY timestamp_utc ROWS UNBOUNDED PRECEDING
               ) AS run_id
        FROM __SRC__
    """)
    add_step(con, steps, "run_len", """
        SELECT *, COUNT(*) OVER (PARTITION BY tracker_id, run_id) AS run_len
        FROM __SRC__
    """)

    if STUCK_HOURS is not None:
        add_step(con, steps, "stuck", f"""
            SELECT *, battery_raw IS NOT NULL AND run_len >= {STUCK_HOURS} * 12 AS stuck
            FROM __SRC__
        """)

    best = fit_geometry(con)
    solar_df = q(con, "SELECT * FROM solar")
    solar_df["astro"] = astro_angle(solar_df["zenith"], solar_df["azimuth"], best).to_numpy()
    con.register("solar_df", solar_df)
    con.execute("CREATE OR REPLACE TABLE solar AS SELECT * FROM solar_df")
    add_step(con, steps, "astro", "SELECT x.*, so.astro FROM __SRC__ x LEFT JOIN solar so USING (timestamp_utc)")

    if NORMAL_TOL is not None:
        ncu_normal = (
            "(auto IS NOT NULL AND CAST(auto AS INTEGER) = 1 AND CAST(manual AS INTEGER) = 0 "
            "AND CAST(cleaning_position AS INTEGER) = 0 AND CAST(limpieza AS INTEGER) = 0 "
            "AND CAST(nieve AS INTEGER) = 0 AND CAST(viento AS INTEGER) = 0)"
        )
        add_step(con, steps, "normal_op", f"""
            SELECT *,
                   CASE WHEN auto IS NOT NULL THEN {ncu_normal}
                        ELSE ABS(ps - astro) <= {NORMAL_TOL} END AS normal_op
            FROM __SRC__
        """)

    return steps, best


def plot_decisions_for_sample(con: duckdb.DuckDBPyConnection) -> None:
    # 1) GHI threshold check
    site_ts = q(con, "SELECT timestamp_utc, any_value(ghi) AS ghi, any_value(elev) AS elev FROM s GROUP BY 1")
    rest = q(con, """
        SELECT FLOOR(ghi) AS ghi_bin, AVG(d_batt) AS mean_batt_change, COUNT(*) AS readings
        FROM s
        WHERE ghi < 50 AND d_batt IS NOT NULL AND d_pos IS NOT NULL AND ABS(d_pos) < 0.1
        GROUP BY 1 ORDER BY 1
    """)

    fig, axes = plt.subplots(1, 3, figsize=(18, 4.5))
    axes[0].scatter(site_ts["elev"], site_ts["ghi"], s=2, alpha=0.3)
    axes[0].set_xlim(-10, 20)
    axes[0].set_ylim(-1, 100)
    axes[0].axhline(5, color="red", ls="--")
    axes[0].set_xlabel("sun elevation (deg)")
    axes[0].set_ylabel("ghi (W/m2)")
    axes[0].set_title("1) ghi vs sun elevation")

    axes[1].hist(site_ts.loc[site_ts["ghi"] < 50, "ghi"], bins=100)
    axes[1].set_yscale("log")
    axes[1].set_xlabel("ghi (W/m2)")
    axes[1].set_ylabel("timestamps (log)")
    axes[1].set_title("2) ghi values below 50")

    axes[2].plot(rest["ghi_bin"] + 0.5, rest["mean_batt_change"], marker=".")
    axes[2].axhline(0, color="grey")
    axes[2].axvline(5, color="red", ls="--")
    axes[2].set_xlabel("ghi (W/m2)")
    axes[2].set_ylabel("mean battery change in 5 min")
    axes[2].set_title("3) battery change when not moving")
    for ax in axes:
        ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

    # 2) spike and movement thresholds
    BIN = 0.05
    change_hist = q(con, """
        SELECT FLOOR(ABS(d_pos) / 0.05) * 0.05 AS change_deg, COUNT(*) AS readings
        FROM s
        WHERE d_pos IS NOT NULL AND ABS(d_pos) < 5
        GROUP BY 1 ORDER BY 1
    """)

    fig, axes = plt.subplots(1, 2, figsize=(15, 4.5))
    m = change_hist[change_hist["change_deg"] > 0]
    axes[0].bar(m["change_deg"] + BIN / 2, m["readings"], width=BIN)
    axes[0].set_yscale("log")
    axes[0].set_ylabel("readings (log)")
    axes[0].set_title("6a) size of 5-minute position changes")
    axes[1].plot(change_hist["change_deg"] + BIN, 100 * change_hist["readings"].cumsum() / change_hist["readings"].sum())
    axes[1].set_ylabel("% of readings with a smaller change")
    axes[1].set_title("6a) cumulative share")
    for ax in axes:
        ax.set_xlabel("|d_pos| (deg)")
        ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

    full_range = q(con, """
        SELECT FLOOR(ABS(d_pos)) AS change_deg,
               COALESCE(ABS(d_pos + d_pos_next) < ABS(d_pos) / 2, FALSE) AS came_back,
               COUNT(*) AS readings
        FROM s
        WHERE d_pos IS NOT NULL AND ABS(d_pos) > 0.5
        GROUP BY ALL ORDER BY 1
    """)
    fig, ax = plt.subplots(figsize=(15, 4.5))
    for came_back, label in [(False, "stayed (real move)"), (True, "came straight back")]:
        g = full_range[full_range["came_back"] == came_back]
        ax.bar(g["change_deg"] + 0.5, g["readings"], width=1, alpha=0.7, label=label)
    ax.set_yscale("log")
    ax.set_xlim(0, 2 * POS_LIMIT)
    ax.set_xlabel("|d_pos| (deg)")
    ax.set_ylabel("readings (log)")
    ax.set_title("6b) 5-minute position changes, full range")
    ax.grid(alpha=0.3)
    ax.legend()
    plt.show()

    q(con, f"""
        SELECT CASE WHEN ABS(d_pos) < 10 THEN 'a) 5-10'
                    WHEN ABS(d_pos) < 20 THEN 'b) 10-20'
                    WHEN ABS(d_pos) < 50 THEN 'c) 20-50'
                    ELSE 'd) 50+' END AS jump_size,
               CASE WHEN d_set IS NULL THEN 'setpoint missing'
                    WHEN ABS(d_set) >= {MOVE_DEG} THEN 'setpoint moved too'
                    ELSE 'setpoint did not move' END AS setpoint,
               COUNT(*) AS jumps_that_came_back
        FROM s
        WHERE ABS(d_pos) > 5 AND ABS(d_pos + d_pos_next) < ABS(d_pos) / 2
        GROUP BY ALL ORDER BY 1, 2
    """)

    # 3) battery runs and stuck threshold
    battery_runs = q(con, """
        WITH top AS (
             SELECT tracker_id, approx_quantile(battery_raw, 0.95) AS high FROM s GROUP BY 1
        ),
        runs AS (
             SELECT tracker_id, run_id, MIN(battery_raw) AS value, COUNT(*) AS len
             FROM s WHERE battery_raw IS NOT NULL
             GROUP BY 1, 2
        )
        SELECT r.value >= t.high AS near_full, r.len * 5 / 60.0 AS hours, COUNT(*) AS runs
        FROM runs r JOIN top t USING (tracker_id)
        GROUP BY ALL
    """)
    fig, ax = plt.subplots(figsize=(15, 4.5))
    for near_full, label in [(False, "not near full"), (True, "near full (top 5% of its values)")]:
        g = battery_runs[battery_runs["near_full"] == near_full].sort_values("hours")
        longer = g["runs"][::-1].cumsum()[::-1] / g["runs"].sum()
        ax.step(g["hours"], longer, where="post", label=label)
    ax.set_yscale("log")
    ax.set_xlim(0, 24)
    ax.set_xlabel("run length (hours with exactly the same battery value)")
    ax.set_ylabel("share of runs at least this long (log)")
    ax.set_title("8) how long the battery value stays identical")
    ax.grid(alpha=0.3)
    ax.legend()
    plt.show()

    # 4) normal operation threshold
    gap = q(con, f"""
        SELECT (auto IS NOT NULL AND CAST(auto AS INTEGER) = 1 AND CAST(manual AS INTEGER) = 0
            AND CAST(cleaning_position AS INTEGER) = 0 AND CAST(limpieza AS INTEGER) = 0
            AND CAST(nieve AS INTEGER) = 0 AND CAST(viento AS INTEGER) = 0) AS ncu_normal,
               FLOOR(ABS(ps - astro)) AS gap_deg, COUNT(*) AS readings
        FROM s
        WHERE auto IS NOT NULL AND is_day AND ps IS NOT NULL AND astro IS NOT NULL
        GROUP BY ALL ORDER BY 2
    """)
    tols = range(1, 41)
    agreement = [
        gap.loc[(gap["gap_deg"] < t) == gap["ncu_normal"], "readings"].sum() / gap["readings"].sum()
        for t in tols
    ]

    fig, axes = plt.subplots(1, 2, figsize=(15, 4.5))
    for ncu_normal, label in [(True, "NCU: normal"), (False, "NCU: not normal")]:
        g = gap[gap["ncu_normal"] == ncu_normal]
        axes[0].bar(g["gap_deg"] + 0.5, g["readings"] / g["readings"].sum(), width=1, alpha=0.6, label=label)
    axes[0].set_yscale("log")
    axes[0].set_xlabel("|setpoint - sun-following angle| (deg)")
    axes[0].set_ylabel("share of readings (log)")
    axes[0].legend()
    axes[1].plot(list(tols), [100 * a for a in agreement], marker=".")
    axes[1].set_xlabel("NORMAL_TOL (deg)")
    axes[1].set_ylabel("% agreement with the NCU")
    for ax in axes:
        ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

    print(json.dumps({"POS_LIMIT": POS_LIMIT, "GHI_NIGHT": GHI_NIGHT, "MOVE_DEG": MOVE_DEG, "SPIKE_DEG": SPIKE_DEG, "MAX_REAL_MOVE": MAX_REAL_MOVE, "STUCK_HOURS": STUCK_HOURS, "MAX_ANGLE": MAX_ANGLE, "NORMAL_TOL": NORMAL_TOL}, indent=2))


def build_all_trackers_layer1(con: duckdb.DuckDBPyConnection, steps: dict[str, str]) -> pd.DataFrame:
    if STUCK_HOURS is None:
        raise ValueError("Set STUCK_HOURS after inspecting the battery-run plot.")
    if NORMAL_TOL is None:
        raise ValueError("Set NORMAL_TOL after inspecting the agreement plot.")

    ncus = q(con, "SELECT DISTINCT ncu_id FROM dim_trackers ORDER BY 1")["ncu_id"].tolist()
    for i, ncu in enumerate(ncus):
        out = (OUT_DIR / f"part_{i:02d}.parquet").as_posix()
        sql = build_sql(
            steps,
            f"SELECT tracker_id, ncu_id, timestamp_utc, battery_raw, position_actual, position_setpoint, "
            f"position_deviation, ghi, gti, ws, auto, manual, cleaning_position, limpieza, nieve, viento "
            f"FROM full5 WHERE ncu_id = '{ncu}'",
        )
        con.execute(f"COPY ({sql}) TO '{out}' (FORMAT parquet)")

    con.execute(f"CREATE OR REPLACE VIEW layer1 AS SELECT * FROM read_parquet('{(OUT_DIR / '*.parquet').as_posix()}')")
    return q(con, "SELECT COUNT(*) AS rows, COUNT(DISTINCT tracker_id) AS trackers FROM layer1")


def compute_layer0_1_pipeline() -> None:
    con = ensure_connection()
    build_solar_table(con)

    steps, _ = build_sample_steps(con, n_sample=100)
    plot_decisions_for_sample(con)

    print("Set STUCK_HOURS and NORMAL_TOL from the plots above, then call build_all_trackers_layer1(con, steps).")
    print("This script intentionally stops before the full export until those plot-based decisions are made.")


def main() -> None:
    compute_layer0_1_pipeline()


if __name__ == "__main__":
    compute_layer0_1_pipeline()