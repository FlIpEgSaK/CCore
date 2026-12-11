"""Interactive terminal menu for generating and running function calls."""

import json
import math
import re
import sys
import textwrap
from typing import Any, Callable, cast

from src.__main__ import load_json_file, load_model, validate_inputs
from src.parser import ConstrainedDecoder


_FUNCTIONS_PATH = "data/input/functions_definition.json"
_DEFAULT_SETTINGS = {
    "name": "Maybe",
    "robot": "1",
    "format": "pretty",
}
_ROBOT_STYLES = {
    "1": (
        "Classic",
        "          /\\\n"
        "     .---/  \\---.\n"
        "    /  .-------.  \\\n"
        "   |  |  {eyes}  |  |\n"
        "   |  | {mouth} |  |\n"
        "   |  '-------'  |\n"
        "   | .---------. |\n"
        "   '==|  M-01  |=='\n"
        "      |  | |  |\n"
        "     _|__|_|__|_\n"
        "    /___________\\",
    ),
    "2": (
        "Friendly",
        "          /\\\n"
        "       .-.__.-.\n"
        "      /  {eyes}  \\\n"
        "     |   {mouth}   |\n"
        "      \\ .-----. /\n"
        "       |  ^_^  |\n"
        "     .-+-------+-.\n"
        "    /  | HELLO |  \\\n"
        "   /___|_______|___\\\n"
        "       /|     |\\\n"
        "      /_|_____|_\\",
    ),
    "3": (
        "Retro",
        "       .------------.\n"
        "       | .--------. |\n"
        "       | | {eyes} | |\n"
        "       | | {mouth}| |\n"
        "       | '--------' |\n"
        "       |  8-BIT OS  |\n"
        "       '====||======='\n"
        "           /||\\\n"
        "          /_||_\\\n"
        "         /__||__\\",
    ),
}
_ANSI_RESET = "\033[0m"


def _paint(text: str, color: str) -> str:
    """Apply terminal color when standard output is interactive."""
    if not sys.stdout.isatty():
        return text
    return f"\033[{color}m{text}{_ANSI_RESET}"


def _show_robot(
    status: str,
    settings: dict[str, str],
    style: str | None = None,
    face: str = "happy",
) -> None:
    """Display a detailed robot with the requested expression and status."""
    robot_style = style or settings["robot"]
    _, template = _ROBOT_STYLES[robot_style]
    eyes = "o   o"
    if robot_style == "2" and face == "happy":
        eyes = _paint("O   O", "96")
    mouth = "\\___/" if face == "happy" else "/---\\"
    robot = template.format(eyes=eyes, mouth=mouth)
    print(f"\n{robot}\n  {settings['name']}: {status}\n")


def _show_main_menu() -> None:
    """Show the numbered choices in colored boxes."""
    print()
    options = (
        ("1) Start", "32"),
        ("2) Customize", "38;5;208"),
        ("3) Exit", "31"),
    )
    for label, color in options:
        content = f"  {label}  "
        border = "+" + "-" * len(content) + "+"
        print(_paint(border, color))
        print(_paint(f"|{content}|", color))
        print(_paint(border, color))


def _show_prompt(prompt: str) -> None:
    """Display the recognized prompt in a readable terminal panel."""
    width = 64
    content_width = width - 4
    lines = textwrap.wrap(prompt, width=content_width) or [""]
    border = "+" + "-" * (width - 2) + "+"
    print(f"\n{border}\n| {'WHAT I HEARD':<{content_width}} |\n{border}")
    for line in lines:
        print(f"| {line:<{content_width}} |")
    print(border)


def _create_decoder() -> ConstrainedDecoder:
    """Load the function definitions and model for this menu session."""
    raw_functions = load_json_file(_FUNCTIONS_PATH)
    functions_data, _ = validate_inputs(raw_functions, [])
    return ConstrainedDecoder(load_model(), functions_data)


def _customize(settings: dict[str, str]) -> None:
    """Change presentation settings without affecting model behavior."""
    while True:
        format_names = {
            "pretty": "Pretty JSON",
            "compact": "Compact JSON",
            "answer": "Answer only",
        }
        print(
            f"\nCustomize {settings['name']}"
            f"\n1) Agent name (current: {settings['name']})"
            "\n2) Robot style"
            f" (current: {_ROBOT_STYLES[settings['robot']][0]})"
            "\n3) Display mode"
            f" (current: {format_names[settings['format']]})"
            "\n4) Return to main menu"
        )
        try:
            choice = input("Choose an option: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nReturning to the main menu.")
            return

        if choice == "1":
            name = input(
                "New agent display name (blank keeps current): "
            ).strip()
            if name:
                settings["name"] = name
        elif choice == "2":
            print(
                "\n".join(
                    f"{style}) {name}"
                    for style, (name, _) in _ROBOT_STYLES.items()
                )
            )
            style = input("Choose a robot style: ").strip()
            if style in _ROBOT_STYLES:
                settings["robot"] = style
            else:
                print("Choose 1, 2, or 3.")
        elif choice == "3":
            print("1) Pretty JSON\n2) Compact JSON\n3) Answer only")
            display_mode = input("Choose a display mode: ").strip()
            if display_mode in {"1", "2", "3"}:
                settings["format"] = {
                    "1": "pretty",
                    "2": "compact",
                    "3": "answer",
                }[display_mode]
            else:
                print("Choose 1, 2, or 3.")
        elif choice == "4":
            return
        else:
            print("Please choose 1, 2, 3, or 4.")


def _execute_function_call(result: object) -> str | float:
    """Execute one validated call using the project's supported operations."""
    call = _as_string_keyed_dict(result, "Function call")

    if set(call) != {"prompt", "name", "parameters"}:
        raise ValueError("The generated function call has an invalid shape.")
    if not isinstance(call["prompt"], str):
        raise ValueError("Function-call prompt must be a string.")
    name = call["name"]
    if not isinstance(name, str):
        raise ValueError("Function name must be a string.")
    parameters = _as_string_keyed_dict(
        call["parameters"], "Function parameters"
    )

    parameter_names = {
        "fn_add_numbers": {"a", "b"},
        "fn_greet": {"name"},
        "fn_reverse_string": {"s"},
        "fn_get_square_root": {"a"},
        "fn_substitute_string_with_regex": {
            "source_string",
            "regex",
            "replacement",
        },
    }
    if name not in parameter_names:
        raise ValueError(f"Unsupported function: {name!r}.")
    if set(parameters) != parameter_names[name]:
        raise ValueError(f"Invalid parameters for {name!r}.")

    if name == "fn_add_numbers":
        first = parameters["a"]
        second = parameters["b"]
        if (
            isinstance(first, bool)
            or not isinstance(first, (int, float))
            or isinstance(second, bool)
            or not isinstance(second, (int, float))
        ):
            raise ValueError("Addition requires two numeric arguments.")
        result_value = float(first) + float(second)
        if not math.isfinite(result_value):
            raise ValueError("The sum is not a finite number.")
        return result_value

    if name == "fn_greet":
        person = parameters["name"]
        if not isinstance(person, str):
            raise ValueError("Greeting requires a string name.")
        return f"Hello, {person}!"

    if name == "fn_reverse_string":
        value = parameters["s"]
        if not isinstance(value, str):
            raise ValueError("Reverse requires a string.")
        return value[::-1]

    if name == "fn_get_square_root":
        value = parameters["a"]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Square root requires a numeric argument.")
        if value < 0:
            raise ValueError("Square root is undefined for negative numbers.")
        return math.sqrt(value)

    source = parameters["source_string"]
    pattern = parameters["regex"]
    replacement = parameters["replacement"]
    if (
        not isinstance(source, str)
        or not isinstance(pattern, str)
        or not isinstance(replacement, str)
    ):
        raise ValueError("Regex replacement requires string arguments.")
    try:
        return re.sub(pattern, replacement, source)
    except re.error as error:
        raise ValueError(f"Invalid regular expression: {error}") from error


def _as_string_keyed_dict(value: object, label: str) -> dict[str, object]:
    """Validate a dynamic mapping before using its keys and values."""
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object.")
    object_dict = cast(dict[object, object], value)
    if any(not isinstance(key, str) for key in object_dict):
        raise ValueError(f"{label} keys must be strings.")
    return cast(dict[str, object], object_dict)


def _show_result(result: dict[str, Any], settings: dict[str, str]) -> None:
    """Display either the function call or its executed return value."""
    if settings["format"] == "answer":
        _show_robot("SPEAKING", settings)
        print(_execute_function_call(result))
        return

    _show_robot("SPEAKING - HERE IS YOUR FUNCTION CALL", settings)
    if settings["format"] == "pretty":
        rendered = json.dumps(result, indent=2, ensure_ascii=False)
    else:
        rendered = json.dumps(
            result, separators=(",", ":"), ensure_ascii=False
        )
    print(rendered)


def _show_dont_know(settings: dict[str, str]) -> None:
    """Show a sad robot when a call cannot be generated or executed."""
    _show_robot("I DON'T KNOW :(", settings, face="sad")


def _show_goodbye(settings: dict[str, str]) -> None:
    """Show the selected happy robot saying goodbye."""
    _show_robot("GOODBYE, Maybe! :)", settings, face="happy")


def _read_prompt() -> str | None:
    """Read one prompt and return None immediately when Escape is pressed."""
    prompt_message = "Tell me what you need (Esc to return): "
    if not sys.stdin.isatty():
        prompt = input(prompt_message)
        return None if prompt == "\x1b" else prompt
    if sys.platform == "win32":
        return _read_windows_prompt(prompt_message)
    return _read_posix_prompt(prompt_message)


def _read_windows_prompt(prompt_message: str) -> str | None:
    """Read a line with immediate Escape handling on Windows terminals."""
    import msvcrt

    get_character = cast(Callable[[], str], getattr(msvcrt, "getwch"))
    print(prompt_message, end="", flush=True)
    characters: list[str] = []
    while True:
        character = get_character()
        if character == "\x1b":
            print()
            return None
        if character in ("\x00", "\xe0"):
            get_character()
            continue
        if character in ("\r", "\n"):
            print()
            return "".join(characters)
        if character in ("\b", "\x7f"):
            if characters:
                characters.pop()
                print("\b \b", end="", flush=True)
            continue
        if character.isprintable():
            characters.append(character)
            print(character, end="", flush=True)


def _read_posix_prompt(prompt_message: str) -> str | None:
    """Read a line in cbreak mode with immediate Escape handling."""
    import termios
    import tty

    get_attributes = cast(
        Callable[[int], list[Any]], getattr(termios, "tcgetattr")
    )
    set_attributes = cast(
        Callable[[int, int, list[Any]], None], getattr(termios, "tcsetattr")
    )
    set_cbreak = cast(Callable[[int], None], getattr(tty, "setcbreak"))
    drain = cast(int, getattr(termios, "TCSADRAIN"))
    file_descriptor = sys.stdin.fileno()
    previous_mode = get_attributes(file_descriptor)
    characters: list[str] = []
    print(prompt_message, end="", flush=True)
    try:
        set_cbreak(file_descriptor)
        while True:
            character = sys.stdin.read(1)
            if not character:
                print()
                return None
            if character == "\x1b":
                print()
                return None
            if character in ("\r", "\n"):
                print()
                return "".join(characters)
            if character in ("\b", "\x7f"):
                if characters:
                    characters.pop()
                    print("\b \b", end="", flush=True)
                continue
            if character.isprintable():
                characters.append(character)
                print(character, end="", flush=True)
    finally:
        set_attributes(file_descriptor, drain, previous_mode)


def _run_session(
    decoder: ConstrainedDecoder | None,
    settings: dict[str, str],
) -> ConstrainedDecoder | None:
    """Accept prompts until the user returns to the main menu."""
    print("\nPress Esc or enter :menu to return to the main menu.")
    while True:
        _show_robot("LISTENING", settings)
        try:
            prompt = _read_prompt()
        except (EOFError, KeyboardInterrupt):
            print("\nReturning to the main menu.")
            return decoder

        if prompt is None or prompt.strip().lower() == ":menu":
            print("\nReturning to the main menu.")
            return decoder
        if not prompt.strip():
            print("I didn't hear a request. Please try again.")
            continue

        _show_prompt(prompt)
        print("Thinking...")
        try:
            if decoder is None:
                decoder = _create_decoder()
            result = decoder.generate(prompt)
            _show_result(result, settings)
        except Exception as error:
            if settings["format"] == "answer":
                _show_dont_know(settings)
            print(
                f"Could not generate or execute the function call: {error}",
                file=sys.stderr,
            )


def main() -> int:
    """Run the interactive start, customization, and exit menu."""
    decoder: ConstrainedDecoder | None = None
    settings = _DEFAULT_SETTINGS.copy()
    print("Call Me Maybe - Interactive Function Caller")

    while True:
        _show_main_menu()
        try:
            choice = input("Choose an option and I'll call it: ").strip()
        except (EOFError, KeyboardInterrupt):
            _show_goodbye(settings)
            return 0

        if choice == "1":
            decoder = _run_session(decoder, settings)
        elif choice == "2":
            try:
                _customize(settings)
            except (EOFError, KeyboardInterrupt):
                print("\nReturning to the main menu.")
        elif choice == "3":
            _show_goodbye(settings)
            return 0
        else:
            print("Please choose 1, 2, or 3.")


if __name__ == "__main__":
    sys.exit(main())
