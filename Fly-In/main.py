"""Application entry point for the Fly-in project."""

import sys
import argparse
from pathlib import Path

from parser import MapFormatError, MapParser
from scheduler import FlyInScheduler, SchedulingError
from simulation_validator import SimulationValidator


def main(argv: list[str] | None = None) -> int:
    """Parse a map, solve it, replay it, and print turn-by-turn output."""
    arguments = sys.argv[1:] if argv is None else argv
    parser = argparse.ArgumentParser(prog="python3 main.py")
    parser.add_argument("map_file")
    parser.add_argument("--visual", "--color", action="store_true")
    try:
        options = parser.parse_args(arguments)
    except SystemExit as error:
        if error.code == 2:
            print("Usage: python3 main.py <map_file> [--visual]", file=sys.stderr)
        return int(error.code)

    try:
        map_data = MapParser().parse_file(Path(options.map_file))
        schedule = FlyInScheduler(map_data).solve()
        result = SimulationValidator().validate(map_data, schedule)
        if not result.is_valid:
            raise SchedulingError(result.errors[0])
    except (MapFormatError, SchedulingError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if options.visual:
        for turn_number, turn in enumerate(schedule, start=1):
            print(f"\033[36mTurn {turn_number}\033[0m: {turn}")
    else:
        for turn in schedule:
            print(turn)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
