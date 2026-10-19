def ft_water_reminder() -> None:
    water = input("Days since last watering: ")

    if int(water) > 2:
        print("Water the plants!")
    else:
        print("Plants are fine")
