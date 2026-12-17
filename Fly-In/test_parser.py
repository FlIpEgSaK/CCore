"""Tests for parsing maps and reporting line-numbered errors."""

from pathlib import Path

import pytest

from model import ZoneRole, ZoneType
from parser import MapFormatError, MapParser
from validator import MapValidator


MAP_DIRECTORY = Path(__file__).parent / "maps"


def test_parses_all_available_maps() -> None:
    """Parse every provided map without requiring a fixed map count."""
    map_paths = sorted(MAP_DIRECTORY.rglob("*.txt"))

    assert map_paths
    for map_path in map_paths:
        map_data = MapParser().parse_file(map_path)
        assert MapValidator().validate(map_data) == ()


def test_accepts_digit_first_dotted_and_unicode_zone_names() -> None:
    """Allow names containing any non-whitespace character except dashes."""
    text = (
        "nb_drones: 1\n"
        "start_hub: 1zone 0 0\n"
        "hub: zone.a 1 0\n"
        "end_hub: sé_1 2 0\n"
        "connection: 1zone-zone.a\n"
        "connection: zone.a-sé_1\n"
    )

    map_data = MapParser().parse(text)

    assert [zone.name for zone in map_data.zones] == ["1zone", "zone.a", "sé_1"]
    assert map_data.connections[0].name == "1zone-zone.a"


def test_preserves_metadata_comments_defaults_and_connection_order() -> None:
    """Read optional attributes and ignore comments without changing link order."""
    text = (
        "# map comment\n"
        "nb_drones: 2\n"
        "start_hub: start -1 0 [color=green max_drones=0] # inline comment\n"
        "hub: slow 0 0 [zone=restricted max_drones=3]\n"
        "end_hub: goal 1 0 [zone=priority]\n"
        "connection: slow-start [max_link_capacity=2]\n"
        "connection: goal-slow\n"
    )

    map_data = MapParser().parse(text)

    assert map_data.zones[0].role is ZoneRole.START
    assert map_data.zones[0].capacity is None
    assert map_data.zones[1].zone_type is ZoneType.RESTRICTED
    assert map_data.zones[1].max_drones == 3
    assert map_data.zones[1].capacity == 3
    assert map_data.zones[2].zone_type is ZoneType.PRIORITY
    assert map_data.zones[2].capacity is None
    assert map_data.connections[0].name == "slow-start"
    assert map_data.connections[0].max_link_capacity == 2
    assert map_data.connections[1].name == "goal-slow"
    assert map_data.connections[1].max_link_capacity == 1


@pytest.mark.parametrize("zone_type", list(ZoneType))
def test_parses_supported_zone_types(zone_type: ZoneType) -> None:
    """Accept each declared zone type for an ordinary hub."""
    text = (
        "nb_drones: 1\n"
        "start_hub: start 0 0\n"
        f"hub: typed_zone 1 0 [zone={zone_type.value}]\n"
        "end_hub: goal 2 0\n"
    )

    parsed_zone = MapParser().parse(text).zones[1]

    assert parsed_zone.zone_type is zone_type
    assert parsed_zone.max_drones == 1
    assert parsed_zone.capacity == 1


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("hub: start 0 0", "Line 1: nb_drones must be the first"),
        (
            "nb_drones: 1\nstart_hub: start 0 0\n"
            "connection: start-goal\nend_hub: goal 1 0",
            "Line 3: connection references zone 'goal' before it is defined",
        ),
        (
            "nb_drones: 1\nstart_hub: start 0 0\nhub: start 1 0\n"
            "end_hub: goal 2 0",
            "Line 3: duplicate zone name 'start'",
        ),
        (
            "nb_drones: 1\nstart_hub: start 0 0\nend_hub: goal 1 0\n"
            "connection: start-goal\nconnection: goal-start",
            "Line 5: duplicate connection",
        ),
        (
            "nb_drones: 1\nstart_hub: start 0 0\nend_hub: goal 1 0\n"
            "connection: start-start",
            "Line 4: a connection cannot link a zone to itself",
        ),
        (
            "nb_drones: 1\nstart_hub: start 0 0\n"
            "connection: start-unknown",
            "Line 3: connection references zone 'unknown' before it is defined",
        ),
        (
            "nb_drones: 1\nstart_hub: start 0 0\nhub: full 1 0 [max_drones=0]\n"
            "end_hub: goal 2 0",
            "Line 3: zone 'full' capacity must be greater than zero",
        ),
        (
            "nb_drones: 1\nstart_hub: start 0 0\nend_hub: goal 1 0\n"
            "connection: start-goal [max_link_capacity=0]",
            "Line 4: connection 'start-goal' capacity must be greater than zero",
        ),
        (
            "nb_drones: 1\nstart_hub: start 0 0\nstart_hub: other 1 0\n"
            "end_hub: goal 2 0",
            "Line 3: duplicate start_hub",
        ),
        (
            "nb_drones: 1\nstart_hub: start 0 0\nend_hub: goal 1 0\n"
            "end_hub: other 2 0",
            "Line 4: duplicate end_hub",
        ),
        (
            "nb_drones: 1\nhub: middle 0 0\nend_hub: goal 1 0",
            "Line 4: map must contain one start_hub",
        ),
        (
            "nb_drones: 1\nstart_hub: start 0 0\nhub: middle 1 0",
            "Line 4: map must contain one end_hub",
        ),
        ("nb_drones: 0", "Line 1: nb_drones must be greater than zero"),
        ("nb_drones: 1\nhub: invalid-name 0 0", "Line 2: malformed hub declaration"),
    ],
)
def test_reports_map_errors_with_source_line(text: str, message: str) -> None:
    """Report source lines for ordering and whole-map validation errors."""
    with pytest.raises(MapFormatError, match=message) as error:
        MapParser().parse(text)

    assert message in str(error.value)


def test_reports_missing_endpoints_at_end_of_file() -> None:
    """Use the line after the final input line when a required endpoint is absent."""
    with pytest.raises(MapFormatError, match="Line 3: map must contain one end_hub"):
        MapParser().parse("nb_drones: 1\nstart_hub: start 0 0")


def test_rejects_malformed_declarations() -> None:
    """Reject malformed declarations and invalid or unsupported metadata."""
    invalid_lines = (
        "nb_drones: many",
        "hub: missing_coordinates 0",
        "hub: invalid_coordinate x 0",
        "hub: invalid_zone 0 0 [zone=unknown]",
        "hub: unknown_property 0 0 [unknown=value]",
        "hub: malformed_option 0 0 [color]",
        "hub: duplicate_option 0 0 [color=blue color=red]",
        "hub: empty_options 0 0 []",
        "hub: invalid_capacity 0 0 [max_drones=not_a_number]",
        "connection: malformed_link",
        "connection: start-end [color=red]",
        "connection: start-end [max_link_capacity=one]",
    )
    for invalid_line in invalid_lines:
        with pytest.raises(MapFormatError, match="Line 2:"):
            MapParser().parse(f"nb_drones: 1\n{invalid_line}")


@pytest.mark.parametrize(
    "path_kind",
    ["missing", "directory", "binary", "empty"],
)
def test_parse_file_reports_file_errors(
    tmp_path: Path, path_kind: str
) -> None:
    """Handle missing, directory, non-UTF-8, and empty input files."""
    path = tmp_path / "map.txt"
    if path_kind == "directory":
        path.mkdir()
    elif path_kind == "binary":
        path.write_bytes(b"\xff")
    elif path_kind == "empty":
        path.write_text("", encoding="utf-8")

    with pytest.raises(MapFormatError, match="Line 1:"):
        MapParser().parse_file(path)
