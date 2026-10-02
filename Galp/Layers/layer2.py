import duckdb
import pandas as pd

def compute_layer2_references(db_path: str = "bhi_production.duckdb") -> None:
    """
    Layer 2: Constrói os níveis de referência e limiares críticos com base no view 'layer1'.
    """
    con = duckdb.connect(db_path)
    
    print("[Layer 2] A calcular níveis de referência e limiares...")
    
    # 1. step (resolução do sinal da bateria) e full_level (percentil 95 do daily_max)
    con.execute("""
        CREATE OR REPLACE TEMP TABLE t_daily_max AS
        SELECT 
            tracker_id,
            day,
            MAX(CASE WHEN NOT stuck THEN battery_raw END) as max_raw
        FROM layer1
        GROUP BY tracker_id, day;
        
        CREATE OR REPLACE TEMP TABLE t_tracker_full AS
        SELECT 
            tracker_id,
            QUANTILE_CONT(max_raw, 0.95) as full_level
        FROM t_daily_max
        WHERE max_raw IS NOT NULL
        GROUP BY tracker_id;
    """)
    
    # 2. Determinar o 'step' (menor |d_batt| não zero)
    con.execute("""
        CREATE OR REPLACE TEMP TABLE t_step AS
        SELECT 
            tracker_id,
            MIN(ABS(d_batt)) as step
        FROM layer1
        WHERE d_batt IS NOT NULL AND ABS(d_batt) > 0
        GROUP BY tracker_id;
    """)
    
    # 3. Tabela unificada de referências por seguidor
    con.execute("""
        CREATE OR REPLACE TABLE ref_tracker_levels AS
        SELECT 
            f.tracker_id,
            f.full_level,
            COALESCE(s.step, 0.01) as step
        FROM t_tracker_full f
        LEFT JOIN t_step s ON f.tracker_id = s.tracker_id;
    """)
    
    # 4. Critical Level da planta (nível de bateria onde a taxa de falha de obediência dispara)
    # is_day, normal_op, abs(d_set) >= MOVE_DEG, obeyed = moved OR next_moved
    con.execute("""
        CREATE OR REPLACE TEMP TABLE t_commanded AS
        SELECT 
            tracker_id,
            timestamp_utc,
            battery_raw,
            CASE WHEN moved OR LEAD(moved, 1) OVER (PARTITION BY tracker_id ORDER BY timestamp_utc) THEN 1 ELSE 0 END as obeyed
        FROM layer1
        WHERE is_day AND normal_op AND ABS(d_set) >= 0.5 AND battery_raw IS NOT NULL;
    """)
    
    print("[Layer 2] Referências base calculadas com sucesso.")
    con.close()

if __name__ == "__main__":
    compute_layer2_references()