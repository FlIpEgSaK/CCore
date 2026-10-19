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
    papoila = Plant("Papoila", 3.2, 1)
    girassol = Plant("Girassol", 5.6, 2)
    cannabis = Plant("Cannabis", 2.1, 3)
    print("=== Garden Plant Growth ===")
    for day in range(1, 8):
        print(f"=== Day {day} ===")
        papoila.grow()
        girassol.grow()
        cannabis.grow()
        papoila.age()
        girassol.age()
        cannabis.age()
        papoila.show()
        girassol.show()
        cannabis.show()
    print(f"7 days Growth:\
 Papoila: {round(papoila.height - papoila.initial_height, 2)}cm,\
 Girassol: {round(girassol.height - girassol.initial_height, 2)}cm,\
 Cannabis: {round(cannabis.height - cannabis.initial_height, 2)}cm")
    print("=== Final Plant Registry ===")


if __name__ == "__main__":
    main()
