"""Integration tests for exact challenge turn counts."""

from pathlib import Path

import pytest

from parser import MapParser
from scheduler import FlyInScheduler
from simulation_validator import SimulationValidator


MAP_DIRECTORY = Path(__file__).parent / "maps"
EXPECTED_TURNS = {
    "01_linear_path.txt": 4,
    "02_simple_fork.txt": 4,
    "03_basic_capacity.txt": 4,
    "01_dead_end_trap.txt": 8,
    "02_circular_loop.txt": 10,
    "03_priority_puzzle.txt": 6,
    "01_maze_nightmare.txt": 13,
    "02_capacity_hell.txt": 16,
    "03_ultimate_challenge.txt": 26,
    "01_the_impossible_dream.txt": 43,
}


@pytest.mark.parametrize("map_name, expected", EXPECTED_TURNS.items())
def test_exact_challenge_turn_count(map_name: str, expected: int) -> None:
    """Produce a replay-valid schedule with the target turn count."""
    map_path = next(MAP_DIRECTORY.rglob(map_name))
    map_data = MapParser().parse_file(map_path)
    turns = FlyInScheduler(map_data).solve()

    assert len(turns) == expected
    assert SimulationValidator().validate(map_data, turns).is_valid
