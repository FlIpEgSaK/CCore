class Plant:
    def __init__(self, name: str, height: float, age: int) -> None:
        self._name = name
        self._height = 0.0
        self._age = 0
        self.set_height(height)
        self.set_age(age)
        self.initial_height = self.get_height()

    # Set height and Age

    def set_height(self, height: float) -> None:
        if height < 0:
            print(f"{self._name}- Error: (That ain't no Height)")
            print("Update rejected.")
            return
        self._height = height

    def set_age(self, age: int) -> None:
        if age < 0:
            print(f"{self._name}- Error: Negative Age!?")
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
        print(f"{self._name},\
 Height: {self.get_height()}cm, Age: {self.get_age()} days old")

    def grow(self) -> None:
        if (self._name == "Papoila"):
            self.set_height(self.get_height() + 0.5)
        elif (self._name == "Girassol"):
            self.set_height(self.get_height() + 7.5)
        elif (self._name == "Cannabis"):
            self.set_height(self.get_height() + 3.0)
        elif (self._name == "Bonsai"):
            self.set_height(self.get_height() + 1.0)
        elif (self._name == "Margarida"):
            self.set_height(self.get_height() + 0.5)

    def aging(self) -> None:
        self.set_age(self.get_age() + 1)


def main() -> None:
    # Visualization
    Bonsai = Plant("Bonsai", 340, -100)
    Margarida = Plant("Margarida", 5, 25)
    Papoila = Plant("Papoila", 1.5, 3)
    Girassol = Plant("Girassol", 1.9, 5)
    Cannabis = Plant("Cannabis", 5.0, 33)
    print("=== Plant Factory Inventory ===", end="\n\n\n")
    print("+++ $Royal Offer$ +++", end="\n")
    Bonsai.show()
    print("=== DON'T LOSE IT!! ===")
    print("|| $Daily Pleasures$ ||")
    Margarida.show()
    Papoila.show()
    Girassol.show()
    Cannabis.show()
    print("=== Know Our Process ===")
    print("=== Plant Aging ===")
    # Iteration for 7 days
    for day in range(1, 8):
        print(f"=== Day {day} ===")
        Bonsai.grow()
        Margarida.grow()
        Papoila.grow()
        Girassol.grow()
        Cannabis.grow()
        Bonsai.aging()
        Margarida.aging()
        Papoila.aging()
        Girassol.aging()
        Cannabis.aging()
        Bonsai.show()
        Margarida.show()
        Papoila.show()
        Girassol.show()
        Cannabis.show()
    print("\nThat's It,Hope U Enjoyed! :)")
    # Difference from day 0 to 7
    print(f"In 7 Single Days, My Baby's Grew:\
 Bonsai: {round(Bonsai.get_height() - Bonsai.initial_height, 3)} cm,\
 Margarida: {round(Margarida.get_height() - Margarida.initial_height, 3)}\
 cm, Papoila: {round(Papoila.get_height() - Papoila.initial_height, 3)} cm,\
 Girassol: {round(Girassol.get_height() - Girassol.initial_height, 3)} cm,\
 Cannabis: {round(Cannabis.get_height() - Cannabis.initial_height, 3)} cm")


if __name__ == "__main__":
    main()
