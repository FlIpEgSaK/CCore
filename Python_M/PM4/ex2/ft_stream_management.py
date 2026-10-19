import sys
import typing


def create_archive_content(content: str) -> str:
    new_content = ""

    for char in content:
        if char == "\n":
            new_content += "#\n"
        else:
            new_content += char

    if len(content) > 0 and content[len(content) - 1] != "\n":
        new_content += "#"

    return new_content


def save_archive(content: str) -> None:
    new_filename: str

    print("Enter new file name (or empty): ", end="")
    sys.stdout.flush()

    new_filename = sys.stdin.readline()

    if len(new_filename) > 0 and new_filename[len(new_filename) - 1] == "\n":
        new_filename = new_filename[:-1]

    if len(new_filename) == 0:
        print("Not saving data.")
        return

    print(f"Saving data to '{new_filename}'")

    new_file: typing.IO[str]
    try:
        new_file = open(new_filename, "w")
        new_file.write(content)
        new_file.close()
    except OSError as e:
        sys.stderr.write(f"[STDERR] Error opening file {new_filename}: {e}\n")
        print("Data not saved.")
        return

    print(f"Data saved in file '{new_filename}'.")


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: python3 {sys.argv[0]} <file>")
        return

    filename = sys.argv[1]

    print("=== Cyber Archives Recovery & Preservation ===")
    print(f"Accessing file '{filename}'")

    archive_file: typing.IO[str]
    try:
        archive_file = open(filename)
        content = archive_file.read()
        archive_file.close()
    except OSError as e:
        sys.stderr.write(f"[STDERR] Error opening file '{filename}': {e}\n")
        return

    print("----")
    print(content, end="")
    if len(content) and content[len(content) - 1] != "\n":
        print()
    print("----")

    print(f"File '{filename}' closed.")

    new_content = create_archive_content(content)

    print("Transform data:")
    print("----")
    print(new_content, end="")
    if len(new_content) and new_content[len(new_content) - 1] != "\n":
        print()
    print("----")

    save_archive(new_content)


main()
