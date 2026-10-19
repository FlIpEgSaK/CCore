def garden_operations(operation_number: int) -> int | float | None:
    op = int(operation_number)

    if (op == 0):
        int("abc")
    elif (op == 1):
        return 10 / 0
    elif (op == 2):
        open("missing_file.txt")
    elif (op == 3):
        return (str("ols") + 5)
    else:
        return int(operation_number)

    return None


def test_error_types() -> None:
    i = 0
    while i <= 4:
        print(i)
        try:
            garden_operations(i)
            print("Operation completed successfully")
        except ValueError:
            print("should be a number to int()")
        except ZeroDivisionError:
            print("tried to divide by zero")
        except FileNotFoundError:
            print("file does not exist")
        except TypeError:
            print("did you try to add a str and a number?")
        i += 1


test_error_types()
