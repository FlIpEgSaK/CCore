class GardenError(Exception):
    def __init__(self, message: str = "Unknown garden error") -> None:
        super().__init__(message)


class PlantError(GardenError):
    def __init__(self, message: str = "Unknown plant error") -> None:
        super().__init__(message)


def water_plant(plant_name: str) -> None:

    if plant_name != plant_name.capitalize():
        raise PlantError(f"Invalid plant name to water: {plant_name}")

    print(f"Watering {plant_name}: [OK]")


def test_watering_system() -> None:

    print("=== Garden Watering System ===")

    print("Testing valid plants...")

    try:
        print("Opening watering system")

        water_plant("Tomato")
        water_plant("Lettuce")
        water_plant("Carrots")

    except PlantError as error:
        print(f"Caught PlantError:  {error}")

    finally:
        print("Closing watering system\n")

    print("Testing invalid plants...")

    try:
        print("Opening watering system")

        water_plant("Tomato")
        water_plant("lettuce")
        water_plant("Carrots")

    except PlantError as error:
        print("Caught PlantError:", error)
        print(".. ending tests and returning to main")
        return

    finally:
        print("Closing watering system\n")


test_watering_system()

print("Cleanup always happens, even with errors!")
