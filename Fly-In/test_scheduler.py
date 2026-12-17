"""Integration tests for exact challenge turn counts."""

from math import ceil
from pathlib import Path

import pytest

from parser import MapParser
from scheduler import FlyInScheduler, SchedulingError
from simulation_validator import SimulationValidator


MAP_DIRECTORY = Path(__file__).parent / "maps"
SUBJECT_OPTIMUM_TURNS = {
    "01_linear_path.txt": 4,
    "02_simple_fork.txt": 4,
    "03_basic_capacity.txt": 4,
    "01_dead_end_trap.txt": 8,
    "02_circular_loop.txt": 10,
    "03_priority_puzzle.txt": 6,
    "01_maze_nightmare.txt": 13,
    "02_capacity_hell.txt": 16,
    "03_ultimate_challenge.txt": 26,
}
OPTIONAL_CHALLENGER_OPTIMUM = 43


@pytest.mark.parametrize(
    "map_name, optimum", SUBJECT_OPTIMUM_TURNS.items()
)
def test_required_maps_meet_subject_turn_limit(
    map_name: str,
    optimum: int,
) -> None:
    """Keep each required schedule within 25% of its subject optimum."""
    map_path = next(MAP_DIRECTORY.rglob(map_name))
    map_data = MapParser().parse_file(map_path)
    turns = FlyInScheduler(map_data).solve()

    assert len(turns) <= ceil(1.25 * optimum)
    assert SimulationValidator().validate(map_data, turns).is_valid


def test_optional_challenger_stays_within_reference_turn_limit() -> None:
    """Keep the optional challenger at its published 43-turn benchmark."""
    map_path = next(MAP_DIRECTORY.rglob("01_the_impossible_dream.txt"))
    map_data = MapParser().parse_file(map_path)
    turns = FlyInScheduler(map_data).solve()

    assert len(turns) == OPTIONAL_CHALLENGER_OPTIMUM
    assert SimulationValidator().validate(map_data, turns).is_valid


@pytest.mark.parametrize(
    "map_name, optimum", SUBJECT_OPTIMUM_TURNS.items()
)
def test_required_maps_match_exact_optimum_bonus(
    map_name: str,
    optimum: int,
) -> None:
    """Keep the supplied maps at their exact-optimum bonus turn counts."""
    map_path = next(MAP_DIRECTORY.rglob(map_name))
    map_data = MapParser().parse_file(map_path)
    turns = FlyInScheduler(map_data).solve()

    assert len(turns) == optimum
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


def test_general_scheduler_counts_restricted_link_when_flight_starts() -> None:
    """Allow a new flight as another drone completes its restricted arrival."""
    map_data = MapParser().parse(
        "nb_drones: 2\n"
        "start_hub: source 0 0\n"
        "hub: slow 1 0 [zone=restricted]\n"
        "end_hub: destination 2 0\n"
        "connection: source-slow [max_link_capacity=1]\n"
        "connection: slow-destination\n"
    )

    turns = FlyInScheduler(map_data).solve()

    assert len(turns) == 4
    assert turns[1] == "D1-slow D2-source-slow"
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
