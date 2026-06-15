import sys
import typing


def display_file(filename: str) -> None:
    cat: typing.IO[str]
    print("\033[1m=== Cyber Archives Recovery ===\033[0m\n")
    print(f"\033[1mAccessing file {filename}\033[0m")
    try:
        cat = open(filename)
        content = cat.read()
        print("---")
        print(f"{content}")
        print("---")
        print("\033[1mDone! Closing now...\033[0m")
        cat.close()
        print(f"File {filename} closed.")
    except OSError as e:
        print(f"There was a problem opening the file: {e}")


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Try: {sys.argv[0]} <file>")
        return

    display_file(sys.argv[1])


main()
