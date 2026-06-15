def secure_archive(
    filename: str,
    action: str = "read",
    content: str = "",
) -> tuple[bool, str]:
    try:
        if action == "read":
            with open(filename, "r") as archive_file:
                return (True, archive_file.read())

        if action == "write":
            with open(filename, "w") as archive_file:
                archive_file.write(content)
                return (True, "Content successfully written to file")

        return (False, "Invalid archive action")
    except OSError as error:
        return (False, f"{error}")


def main() -> None:
    print("=== Cyber Archives Security ===\n")

    print("Using 'secure_archive' to read from a nonexistent file:")
    print(secure_archive("/not/existing/file"))

    print("\nUsing 'secure_archive' to read from an inaccessible file:")
    print(secure_archive("/etc/master.passwd"))

    print("\nUsing 'secure_archive' to read from a regular file:")
    result = secure_archive("ancient_fragment.txt")
    print(result)

    print("\nUsing 'secure_archive' to write previous content to a new file:")
    if result[0] is True:
        print(secure_archive("new_fragment.txt", "write", result[1]))


main()
