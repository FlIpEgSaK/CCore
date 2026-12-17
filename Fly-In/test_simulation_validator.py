"""Tests for independent replay of valid and invalid drone simulations."""

from pathlib import Path

import pytest

from model import MapData
from parser import MapParser
from simulation_validator import SimulationValidator, ValidationResult


MAP_DIRECTORY = Path(__file__).parent / "maps"
VALIDATOR = SimulationValidator()


def _parse_map(text: str) -> MapData:
    """Parse a small test map with the production map parser."""
    return MapParser().parse(text)


def _linear_map() -> MapData:
    """Load the supplied two-drone linear path map."""
    return MapParser().parse_file(MAP_DIRECTORY / "easy" / "01_linear_path.txt")


def _restricted_map(connection: str = "start-slow") -> MapData:
    """Build a one-drone map with one restricted zone and controllable link order."""
    return _parse_map(
        "nb_drones: 1\n"
        "start_hub: start 0 0\n"
        "hub: slow 1 0 [zone=restricted]\n"
        "end_hub: goal 2 0\n"
        f"connection: {connection}\n"
        "connection: slow-goal\n"
    )


@pytest.mark.parametrize(
    ("map_data", "turns"),
    [
        (
            _linear_map(),
            [
                "D1-waypoint1",
                "D1-waypoint2 D2-waypoint1",
                "D1-goal D2-waypoint2",
                "D2-goal",
            ],
        ),
        (
            MapParser().parse_file(MAP_DIRECTORY / "easy" / "02_simple_fork.txt"),
            [
                "D1-junction D2-junction",
                "D1-path_a D2-path_b D3-junction D4-junction",
                "D1-goal D2-goal D3-path_a D4-path_b",
                "D3-goal D4-goal",
            ],
        ),
        (
            MapParser().parse_file(
                MAP_DIRECTORY / "medium" / "03_priority_puzzle.txt"
            ),
            [
                "D1-start-slow_path1",
                "D1-slow_path1 D2-fast_junction",
                "D1-slow_path2 D2-fast_path D3-fast_junction",
                "D1-merge_point D2-merge_point D3-fast_path D4-fast_junction",
                "D1-goal D2-goal D3-merge_point D4-fast_path D5-fast_junction",
                "D3-goal D4-merge_point D5-fast_path",
                "D4-goal D5-merge_point",
                "D5-goal",
            ],
        ),
    ],
)
def test_accepts_handmade_valid_simulations(
    map_data: MapData, turns: list[str]
) -> None:
    """Accept complete schedules for linear, fork, and restricted-zone maps."""
    result = VALIDATOR.validate(map_data, turns)

    assert result == ValidationResult(True, len(turns), ())


def test_reports_unknown_drone() -> None:
    """Reject a token for a drone outside the map's configured range."""
    result = VALIDATOR.validate(_linear_map(), ["D3-waypoint1"])

    assert not result.is_valid
    assert "Turn 1" in result.errors[0]
    assert "unknown drone D3" in result.errors[0]


def test_reports_move_without_connection() -> None:
    """Reject a direct move when no link connects the current and target zones."""
    result = VALIDATOR.validate(_linear_map(), ["D1-goal"])

    assert "no connection" in result.errors[0]
    assert "drone D1" in result.errors[0]


def test_reports_unknown_destination_zone() -> None:
    """Reject a destination name that is not present in the map."""
    result = VALIDATOR.validate(_linear_map(), ["D1-missing"])

    assert "Turn 1" in result.errors[0]
    assert "drone D1" in result.errors[0]
    assert "unknown zone 'missing'" in result.errors[0]


def test_reports_entry_into_blocked_zone() -> None:
    """Reject entering a blocked hub even when a link to it exists."""
    map_data = _parse_map(
        "nb_drones: 1\n"
        "start_hub: start 0 0\n"
        "hub: closed 1 0 [zone=blocked]\n"
        "end_hub: goal 2 0\n"
        "connection: start-closed\n"
        "connection: closed-goal\n"
    )

    result = VALIDATOR.validate(map_data, ["D1-closed"])

    assert "drone D1" in result.errors[0]
    assert "blocked zone 'closed'" in result.errors[0]


def test_reports_zone_capacity_overflow() -> None:
    """Apply zone limits after simultaneous departures and arrivals."""
    map_data = _parse_map(
        "nb_drones: 2\n"
        "start_hub: start 0 0\n"
        "hub: left 1 0\n"
        "hub: right 1 1\n"
        "hub: merge 2 0 [max_drones=1]\n"
        "end_hub: goal 3 0\n"
        "connection: start-left\n"
        "connection: start-right\n"
        "connection: left-merge\n"
        "connection: right-merge\n"
        "connection: merge-goal\n"
    )

    result = VALIDATOR.validate(
        map_data,
        ["D1-left D2-right", "D1-merge D2-merge"],
    )

    assert "Turn 2" in result.errors[0]
    assert "drone D2" in result.errors[0]
    assert "capacity 1 of zone 'merge'" in result.errors[0]


def test_accepts_very_high_zone_and_link_capacities() -> None:
    """Treat large declared capacities as valid finite limits."""
    map_data = _parse_map(
        "nb_drones: 2\n"
        "start_hub: start 0 0\n"
        "hub: middle 1 0 [max_drones=1000000000]\n"
        "end_hub: goal 2 0\n"
        "connection: start-middle [max_link_capacity=1000000000]\n"
        "connection: middle-goal [max_link_capacity=1000000000]\n"
    )

    result = VALIDATOR.validate(
        map_data,
        ["D1-middle D2-middle", "D1-goal D2-goal"],
    )

    assert result == ValidationResult(True, 2, ())


def test_reports_shared_link_capacity_overflow() -> None:
    """Count all same-turn movements on a shared bidirectional link."""
    result = VALIDATOR.validate(
        _linear_map(),
        ["D1-waypoint1 D2-waypoint1"],
    )

    assert "Turn 1" in result.errors[0]
    assert "drone D2" in result.errors[0]
    assert "shared capacity 1" in result.errors[0]


def test_requires_restricted_flight_to_finish_on_next_turn() -> None:
    """Reject a simulation that omits the required restricted-zone arrival."""
    result = VALIDATOR.validate(
        _restricted_map(),
        ["D1-start-slow", "   "],
    )

    assert "Turn 2" in result.errors[0]
    assert "drone D1" in result.errors[0]
    assert "must finish its restricted move" in result.errors[0]


def test_rejects_a_drone_moving_elsewhere_while_in_flight() -> None:
    """Require the in-flight drone to arrive at its restricted destination."""
    result = VALIDATOR.validate(
        _restricted_map(),
        ["D1-start-slow", "D1-goal"],
    )

    assert "Turn 2" in result.errors[0]
    assert "drone D1" in result.errors[0]
    assert "must finish its restricted move" in result.errors[0]


def test_reports_undelivered_drone_at_end_of_output() -> None:
    """Reject a schedule that stops while a drone is still in a zone."""
    result = VALIDATOR.validate(_linear_map(), ["D1-waypoint1"])

    assert "Turn 1" in result.errors[0]
    assert "drone D1" in result.errors[0]
    assert "not delivered" in result.errors[0]


def test_requires_map_order_for_restricted_flight_token() -> None:
    """Reject an in-flight token whose link endpoints are reversed."""
    result = VALIDATOR.validate(
        _restricted_map("slow-start"),
        ["D1-start-slow"],
    )

    assert "Turn 1" in result.errors[0]
    assert "drone D1" in result.errors[0]
    assert "wrong zone order" in result.errors[0]


def test_counts_both_directions_of_a_swap_against_link_capacity() -> None:
    """Reject two drones swapping over a capacity-one bidirectional link."""
    map_data = _parse_map(
        "nb_drones: 2\n"
        "start_hub: start 0 0\n"
        "hub: left 1 0\n"
        "hub: right 1 1\n"
        "end_hub: goal 2 0\n"
        "connection: start-left\n"
        "connection: start-right\n"
        "connection: left-right [max_link_capacity=1]\n"
        "connection: left-goal\n"
        "connection: right-goal\n"
    )

    result = VALIDATOR.validate(
        map_data,
        ["D1-left D2-right", "D1-right D2-left"],
    )

    assert "Turn 2" in result.errors[0]
    assert "drone D2" in result.errors[0]
    assert "shared capacity 1" in result.errors[0]


def test_restricted_link_capacity_does_not_count_arrival_turn() -> None:
    """Count the link on departure, then allow the next flight on arrival."""
    map_data = _parse_map(
        "nb_drones: 2\n"
        "start_hub: start 0 0\n"
        "hub: slow 1 0 [zone=restricted]\n"
        "end_hub: goal 2 0\n"
        "connection: start-slow [max_link_capacity=1]\n"
        "connection: slow-goal\n"
    )

    result = VALIDATOR.validate(
        map_data,
        [
            "D1-start-slow",
            "D1-slow D2-start-slow",
            "D1-goal D2-slow",
            "D2-goal",
        ],
    )

    assert result == ValidationResult(True, 4, ())


def test_restricted_departures_still_share_link_capacity() -> None:
    """Reject simultaneous restricted-flight starts over a capacity-one link."""
    map_data = _parse_map(
        "nb_drones: 2\n"
        "start_hub: start 0 0\n"
        "hub: slow 1 0 [zone=restricted]\n"
        "end_hub: goal 2 0\n"
        "connection: start-slow [max_link_capacity=1]\n"
        "connection: slow-goal\n"
    )

    result = VALIDATOR.validate(map_data, ["D1-start-slow D2-start-slow"])

    assert "Turn 1" in result.errors[0]
    assert "shared capacity 1" in result.errors[0]


def test_requires_flight_token_to_enter_restricted_zone() -> None:
    """Reject the one-turn token shape for a restricted-zone destination."""
    result = VALIDATOR.validate(_restricted_map(), ["D1-slow"])

    assert "drone D1" in result.errors[0]
    assert "must start a restricted flight" in result.errors[0]


def test_parse_turns_ignores_blank_lines_and_extra_whitespace() -> None:
    """Normalize output lines and return no turns for empty output."""
    assert SimulationValidator.parse_turns("") == []
    assert SimulationValidator.parse_turns(" \n D1-a   D2-b \n\nD1-c\n") == [
        "D1-a D2-b",
        "D1-c",
    ]
