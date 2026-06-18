class GardenError(Exception):
    def __init__(self, message: str = "Unknown Garden Error") -> None:
        super().__init__(message)


class PlantError(GardenError):
    def __init__(self, message: str = "Unknown Plant Error") -> None:
        super().__init__(message)


class WaterError(GardenError):
    def __init__(self, message: str = "Unknown Water Error") -> None:
        super().__init__(message)


def check_plant() -> None:
    raise PlantError("The tomato plant is wilting...")


def check_water() -> None:
    raise WaterError("Not enough water in the tank!!")


def test_custom_errors() -> None:

    print("=== Custom Garden Errors Demo ===")

    # Catch PlantError specifically
    try:
        print("Testing PlantError...")
        check_plant()

    except PlantError as error:
        print("Caught PlantError:", error)

    # Catch WaterError specifically
    try:
        print("Testing WaterError...")
        check_water()

    except WaterError as error:
        print("Caught WaterError:", error)

    # Catch all garden-related errors
    print("Testing catching all garden errors...")

    try:
        check_plant()

    except GardenError as error:
        print("Caught GardenError:", error)

    try:
        check_water()

    except GardenError as error:
        print("Caught GardenError:", error)

    print("All custom error types work correctly!")


test_custom_errors()
