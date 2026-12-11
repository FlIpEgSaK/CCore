"""Integration tests for exact challenge turn counts."""

from pathlib import Path

import pytest

from parser import MapParser
from scheduler import FlyInScheduler, SchedulingError
from simulation_validator import SimulationValidator


MAP_DIRECTORY = Path(__file__).parent / "maps"
SUBJECT_TURN_LIMITS = {
    "01_linear_path.txt": 6,
    "02_simple_fork.txt": 8,
    "03_basic_capacity.txt": 6,
    "01_dead_end_trap.txt": 12,
    "02_circular_loop.txt": 15,
    "03_priority_puzzle.txt": 12,
    "01_maze_nightmare.txt": 30,
    "02_capacity_hell.txt": 35,
    "03_ultimate_challenge.txt": 45,
}
OPTIONAL_CHALLENGER_LIMIT = 45


@pytest.mark.parametrize("map_name, limit", SUBJECT_TURN_LIMITS.items())
def test_required_maps_meet_subject_turn_limit(
    map_name: str,
    limit: int,
) -> None:
    """Produce a replay-valid schedule within each subject benchmark."""
    map_path = next(MAP_DIRECTORY.rglob(map_name))
    map_data = MapParser().parse_file(map_path)
    turns = FlyInScheduler(map_data).solve()

    assert len(turns) <= limit
    assert SimulationValidator().validate(map_data, turns).is_valid


def test_optional_challenger_stays_within_reference_turn_limit() -> None:
    """Keep the optional challenger supported without making it a core target."""
    map_path = next(MAP_DIRECTORY.rglob("01_the_impossible_dream.txt"))
    map_data = MapParser().parse_file(map_path)
    turns = FlyInScheduler(map_data).solve()

    assert len(turns) <= OPTIONAL_CHALLENGER_LIMIT
    assert SimulationValidator().validate(map_data, turns).is_valid


def test_general_scheduler_handles_unnamed_capacity_chain() -> None:
    """Schedule an arbitrary map without relying on challenge-map names."""
    map_data = MapParser().parse(
        "nb_drones: 3\n"
        "start_hub: source 0 0\n"
        "hub: alpha 1 0 [max_drones=1]\n"
        "hub: beta 2 0 [max_drones=1]\n"
        "end_hub: destination 3 0\n"
        "connection: source-alpha\n"
        "connection: alpha-beta\n"
        "connection: beta-destination\n"
    )

    turns = FlyInScheduler(map_data).solve()

    assert len(turns) == 5
    assert SimulationValidator().validate(map_data, turns).is_valid


def test_general_scheduler_reserves_restricted_link_for_both_turns() -> None:
    """Pipeline restricted flights without oversubscribing either link turn."""
    map_data = MapParser().parse(
        "nb_drones: 2\n"
        "start_hub: source 0 0\n"
        "hub: slow 1 0 [zone=restricted]\n"
        "end_hub: destination 2 0\n"
        "connection: source-slow [max_link_capacity=1]\n"
        "connection: slow-destination\n"
    )

    turns = FlyInScheduler(map_data).solve()

    assert len(turns) == 5
    assert SimulationValidator().validate(map_data, turns).is_valid


def test_general_scheduler_reports_disconnected_map() -> None:
    """Report a validly parsed map with no route instead of returning a plan."""
    map_data = MapParser().parse(
        "nb_drones: 1\n"
        "start_hub: source 0 0\n"
        "end_hub: destination 1 0\n"
    )

    with pytest.raises(SchedulingError, match="no valid path"):
        FlyInScheduler(map_data).solve()
