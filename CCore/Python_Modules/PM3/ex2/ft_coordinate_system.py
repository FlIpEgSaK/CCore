import math


def get_player_pos() -> tuple[float, float, float]:
    while True:
        coords = input("Enter new coordinates as floats in format 'x,y,z': ")
        parts = coords.split(",")

        if len(parts) != 3:
            print("Invalid syntax")
            continue

        values: list[float] = []
        i = 0

        while i < len(parts):
            param = parts[i].strip()
            try:
                values.append(float(param))
            except ValueError as error:
                print(f"Error on parameter '{param}': {error}")
                break
            i = i + 1

        if len(values) == 3:
            return (values[0], values[1], values[2])


def distance_to_center(pos: tuple[float, float, float]) -> float:
    return math.sqrt(pos[0] ** 2 + pos[1] ** 2 + pos[2] ** 2)


def distance_between(
    pos1: tuple[float, float, float],
    pos2: tuple[float, float, float],
) -> float:
    return math.sqrt(
        (pos2[0] - pos1[0]) ** 2
        + (pos2[1] - pos1[1]) ** 2
        + (pos2[2] - pos1[2]) ** 2
    )


print("=== Player Coordinates System ===")

print("Let's do a first set, shall we?")
first_pos = get_player_pos()

print(f"Got a first tuple: {first_pos}")
print(f"It includes: X = {first_pos[0]}, Y = {first_pos[1]},\
 Z = {first_pos[2]}")
print(f"Distance to center: {round(distance_to_center(first_pos), 4)}")

print("Get a second set of coordinates")
second_pos = get_player_pos()

distance = distance_between(first_pos, second_pos)
print(f"Distance between the 2 sets of coordinates: {round(distance, 4)}")
