class Plant:
    def __init__(self, name: str, height: float, age: int) -> None:
        self.name = name
        self.height = height
        self.age_days = age
        self.initial_height = height

    def show(self) -> None:
        print(f"{self.name} Height: {self.height}cm,\
 Age: {self.age_days} Days old")

    def grow(self) -> None:
        if self.name == "Papoila":
            if self.age_days > 5:
                self.height += 0.5
            elif self.age_days <= 5:
                self.height += 2
        elif self.name == "Girassol":
            if self.age_days > 5:
                self.height += 3
            elif self.age_days <= 5:
                self.height += 7
        elif self.name == "Cannabis":
            if self.age_days > 5:
                self.height += 2
            elif self.age_days <= 5:
                self.height += 9

    def age(self) -> None:
        self.age_days += 1


def main() -> None:
    Papoila = Plant("Papoila", 3.2, 1)
    Girassol = Plant("Girassol", 5.6, 2)
    Cannabis = Plant("Cannabis", 2.1, 3)
    print("=== Garden Plant Growth ===")
    for day in range(1, 8):
        print(f"=== Day {day} ===")
        Papoila.grow()
        Girassol.grow()
        Cannabis.grow()
        Papoila.age()
        Girassol.age()
        Cannabis.age()
        Papoila.show()
        Girassol.show()
        Cannabis.show()
    print(f"7 days Growth:\
 Papoila: {round(Papoila.height - Papoila.initial_height, 2)}cm,\
 Girassol: {round(Girassol.height - Girassol.initial_height, 2)}cm,\
 Cannabis: {round(Cannabis.height - Cannabis.initial_height, 2)}cm")
    print("=== Final Plant Registry ===")


if __name__ == "__main__":
    main()
