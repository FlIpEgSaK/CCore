def input_temperature(temp_str: str) -> int:
    return int(temp_str)


def test_temperature() -> None:
    print("=+= Garden Temperature =+=")

    print("Setting Temperature to 25°C")
    try:
        temp = input_temperature("25")
        print("Temperature is now ", temp, "°C")
    except ValueError as e:
        print("Caught input_temperature error: ", e)

    print("Increasing Temperature to 'abc'??")
    try:
        temp = input_temperature("abc")
        print("Temperature is now ", temp, "°C")
    except ValueError as e:
        print("Caught input_temperature error: ", e)

    print("All tests completed - program didn't crash!")


test_temperature()
