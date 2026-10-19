def input_temperature(temp_str: str) -> int:
    temp = int(temp_str)
    if (temp > 40):
        raise Exception("That's too hot, try less than 40")
    elif (temp < 0):
        raise Exception("Oook tooO cOold, try at least 0")
    else:
        return temp


def test_temperature() -> None:
    print("=+= Garden Temperature =+=")

    tests = ["abc", "100", "25", "-50"]

    for value in tests:
        print("Lets try...", value)
        try:
            tmp = input_temperature(value)
            print("Temperature is now ", tmp, "°C", "\n")
        except Exception as e:
            print("Caught input_temperature error: ", e, "\n")

    print("All tests completed - program didn't crash!")


test_temperature()
