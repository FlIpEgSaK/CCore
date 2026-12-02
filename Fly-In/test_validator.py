"""Tests for semantic checks performed after parsing."""

from model import Connection, MapData, Zone, ZoneRole
from validator import MapValidator


def test_accepts_a_structurally_valid_map() -> None:
    """Return no errors for a map with endpoints and valid links."""
    map_data = MapData(
        drone_count=2,
        zones=(
            Zone(name="start", x=0, y=0, role=ZoneRole.START),
            Zone(name="middle", x=1, y=0, role=ZoneRole.HUB),
            Zone(name="goal", x=2, y=0, role=ZoneRole.END),
        ),
        connections=(
            Connection(zone1="start", zone2="middle"),
            Connection(zone1="middle", zone2="goal"),
        ),
    )

    assert MapValidator().validate(map_data) == ()


def test_reports_invalid_counts_zones_and_connections() -> None:
    """Collect count, role, capacity, endpoint, and duplicate-link errors."""
    map_data = MapData(
        drone_count=-1,
        zones=(
            Zone(
                name="start",
                x=0,
                y=0,
                role=ZoneRole.START,
                max_drones=0,
            ),
            Zone(name="start", x=1, y=0, role=ZoneRole.START),
        ),
        connections=(
            Connection(
                zone1="start",
                zone2="missing",
                max_link_capacity=0,
            ),
            Connection(zone1="start", zone2="start"),
            Connection(zone1="missing", zone2="start"),
        ),
    )

    errors = MapValidator().validate(map_data)

    assert any("nb_drones" in error for error in errors)
    assert any("duplicate zone name" in error for error in errors)
    assert any("map must contain one end_hub" in error for error in errors)
    assert any("capacity must be greater than zero" in error for error in errors)
    assert any("unknown zone 'missing'" in error for error in errors)
    assert any("cannot link a zone to itself" in error for error in errors)
    assert any("duplicate connection" in error for error in errors)
    assert all(error.startswith("Line ") for error in errors)
