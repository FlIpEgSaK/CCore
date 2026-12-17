"""Application entry point for the Fly-in project."""

import sys
import argparse
from pathlib import Path

from parser import MapFormatError, MapParser
from scheduler import FlyInScheduler, SchedulingError
from simulation_validator import SimulationValidator
from visualizer import (
    VisualizerError,
    format_capacity_info,
    format_watch_lines,
)


_ANSI_COLOR_CODES = {
    "black": "30",
    "red": "31",
    "green": "32",
    "yellow": "33",
    "blue": "34",
    "purple": "35",
    "magenta": "35",
    "cyan": "36",
    "white": "37",
    "orange": "38;5;208",
    "brown": "38;5;94",
    "darkred": "38;5;88",
    "maroon": "38;5;88",
    "gold": "38;5;220",
    "violet": "38;5;135",
    "crimson": "38;5;160",
    "lime": "38;5;118",
}


def _visual_token(token: str, zone_colors: dict[str, str | None]) -> str:
    """Color a movement token using the destination zone's parsed color."""
    destination = token.rsplit("-", maxsplit=1)[-1]
    color = zone_colors.get(destination)
    color_code = _ANSI_COLOR_CODES.get(color.lower(), "36") if color else "36"
    return f"\033[{color_code}m{token}\033[0m"


def main(argv: list[str] | None = None) -> int:
    """Parse a map, solve it, replay it, and print turn-by-turn output."""
    arguments = sys.argv[1:] if argv is None else argv
    parser = argparse.ArgumentParser(prog="python3 main.py")
    parser.add_argument("map_file")
    parser.add_argument(
        "--visual",
        "--color",
        action="store_true",
        help="print colorized schedule tokens in the terminal",
    )
    parser.add_argument(
        "--capacity-info",
        action="store_true",
        help="print zone and shared-link capacities to stderr",
    )
    parser.add_argument(
        "--watch",
        nargs=2,
        metavar=("ZONE", "CONNECTION"),
    )
    try:
        options = parser.parse_args(arguments)
    except SystemExit as error:
        if error.code == 2:
            print(
                "Usage: python3 main.py <map_file> "
                "[--visual] [--capacity-info] [--watch ZONE CONNECTION]",
                file=sys.stderr,
            )
        return error.code if isinstance(error.code, int) else 1

    try:
        map_data = MapParser().parse_file(Path(options.map_file))
        schedule = FlyInScheduler(map_data).solve()
        result = SimulationValidator().validate(map_data, schedule)
        if not result.is_valid:
            raise SchedulingError(result.errors[0])
        if options.capacity_info:
            print(format_capacity_info(map_data), file=sys.stderr)
        if options.watch is not None:
            for line in format_watch_lines(
                map_data, schedule, *options.watch
            ):
                print(line, file=sys.stderr)
    except (
        MapFormatError,
        SchedulingError,
        VisualizerError,
        OSError,
    ) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if options.visual:
        zone_colors = {
            zone.name: zone.color
            for zone in map_data.zones
        }
        for turn_number, turn in enumerate(schedule, start=1):
            colored_tokens = " ".join(
                _visual_token(token, zone_colors) for token in turn.split()
            )
            print(f"\033[36mTurn {turn_number}\033[0m: {colored_tokens}")
    else:
        for turn in schedule:
            print(turn)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
