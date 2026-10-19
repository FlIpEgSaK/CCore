class Plant:
    def __init__(self, name: str, height: float, age: int) -> None:
        self._name = name
        self._height = 0.0
        self._age = 0
        self.set_height(height)
        self.set_age(age)

    # Set height and Age

    def set_height(self, height: float) -> None:
        if height < 0:
            print(f"{self._name} - Error: (That ain't no Height)")
            print("Update rejected.")
            return
        self._height = height

    def set_age(self, age: int) -> None:
        if age < 0:
            print(f"{self._name} - Error: Negative Age!?")
            print("Update rejected.")
            return
        self._age = age

    # Get Height and age

    def get_age(self) -> int:
        return self._age

    def get_height(self) -> float:
        return self._height

    #  -------- Method's --------
    def show(self) -> None:
        print(f"Plant Status: {self._name},\
 {self.get_height()}cm, {self.get_age()} days old")


def main() -> None:
    print("=== Garden Security System ===")

    rose = Plant("Rose", 25.0, 30)
    rose.show()
    print()

    print("Trying invalid height...")
    rose.set_height(-10.0)
    rose.show()
    print()

    print("Trying invalid age...")
    rose.set_age(-5)
    rose.show()
    print()

    print("Creating plant with invalid initial data...")
    broken = Plant("Broken Plant", -20.0, -3)
    broken.show()
    print()


if __name__ == "__main__":
    main()
