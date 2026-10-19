from dataclasses import dataclass
import sys

from mazegen import MazeGenerator, Position


WALL_COLORS: dict[str, str] = {
    "default": "",
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "magenta": "\033[35m",
    "cyan": "\033[36m",
}


@dataclass(frozen=True)
class MazeConfig:
    """Store parsed maze configuration values."""

    width: int
    height: int
    entry: Position
    exit: Position
    output_file: str
    perfect: bool
    seed: int | None = None
    algorithm: str = "backtracker"


def parse_bool(value: str) -> bool:
    """Parse a boolean value from the configuration file."""
    lowered = value.strip().lower()

    if lowered == "true":
        return True

    if lowered == "false":
        return False

    raise ValueError(f"Invalid boolean value: {value}")


def parse_position(value: str) -> Position:
    """Parse a position written as x,y."""
    parts = value.split(",")

    if len(parts) != 2:
        raise ValueError(f"Invalid position value: {value}")

    try:
        x = int(parts[0].strip())
        y = int(parts[1].strip())
    except ValueError as error:
        raise ValueError(f"Invalid position value: {value}") from error

    return (x, y)


def parse_optional_int(value: str) -> int | None:
    """Parse an optional integer value."""
    stripped = value.strip()

    if stripped == "":
        return None

    try:
        return int(stripped)
    except ValueError as error:
        raise ValueError(f"Invalid integer value: {value}") from error


def parse_config_file(path: str) -> MazeConfig:
    """Parse a maze configuration file."""
    values: dict[str, str] = {}

    try:
        with open(path, "r", encoding="utf-8") as config_file:
            for line_number, raw_line in enumerate(config_file, start=1):
                line = raw_line.strip()

                if line == "" or line.startswith("#"):
                    continue

                if "=" not in line:
                    raise ValueError(
                        f"Invalid syntax on line {line_number}: "
                        f"{raw_line.strip()}"
                    )

                key, value = line.split("=", 1)
                key = key.strip().upper()
                value = value.strip()

                if key == "":
                    raise ValueError(f"Empty key on line {line_number}")

                if key in values:
                    raise ValueError(f"Duplicate key: {key}")

                values[key] = value
    except OSError as error:
        raise ValueError(f"Could not read config file: {path}") from error

    required_keys = {
        "WIDTH",
        "HEIGHT",
        "ENTRY",
        "EXIT",
        "OUTPUT_FILE",
        "PERFECT",
    }

    missing_keys = required_keys - values.keys()

    if missing_keys:
        missing = ", ".join(sorted(missing_keys))
        raise ValueError(f"Missing required config key(s): {missing}")

    try:
        width = int(values["WIDTH"])
        height = int(values["HEIGHT"])
    except ValueError as error:
        raise ValueError("WIDTH and HEIGHT must be integers") from error

    return MazeConfig(
        width=width,
        height=height,
        entry=parse_position(values["ENTRY"]),
        exit=parse_position(values["EXIT"]),
        output_file=values["OUTPUT_FILE"],
        perfect=parse_bool(values["PERFECT"]),
        seed=parse_optional_int(values.get("SEED", "")),
        algorithm=values.get("ALGORITHM", "backtracker").lower(),
    )


def interactive_loop(maze: MazeGenerator, output_file: str) -> None:
    """Display an interactive terminal menu for the maze."""
    show_path = True
    color_names = list(WALL_COLORS.keys())
    color_index = 0

    while True:
        color_name = color_names[color_index]
        wall_color = WALL_COLORS[color_name]

        print()
        print(maze.render_ascii(show_path=show_path, wall_color=wall_color))
        print()
        print("1: regenerate maze")
        print("2: show/hide path")
        print("3: change wall colour")
        print("4: quit")
        print(f"Current wall colour: {color_name}")

        try:
            choice = input("Choice: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting maze generator.")
            return

        if choice == "1":
            maze.generate()
            maze.write_to_file(output_file)
            print(f"Maze regenerated and written to {output_file}")
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            color_index = (color_index + 1) % len(color_names)
        elif choice == "4":
            return
        else:
            print("Invalid choice")


def run(config_path: str) -> None:
    """Run the maze generator from a configuration file."""
    config = parse_config_file(config_path)

    maze = MazeGenerator(
        width=config.width,
        height=config.height,
        entry=config.entry,
        exit_=config.exit,
        seed=config.seed,
        perfect=config.perfect,
        algorithm=config.algorithm,
    )

    maze.generate()
    maze.write_to_file(config.output_file)

    print(f"Maze written to {config.output_file}")
    interactive_loop(maze, config.output_file)


def main(argv: list[str]) -> int:
    """Program entry point."""
    if len(argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt")
        return 1

    try:
        run(argv[1])
    except ValueError as error:
        print(f"Error: {error}")
        return 1
    except KeyboardInterrupt:
        print("\nProgram Interrupted.")
        return 130

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
