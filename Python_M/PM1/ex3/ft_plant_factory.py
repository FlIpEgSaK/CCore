class Plant:
    def __init__(
        self,
        name: str,
        height: float,
        age: int,
    ) -> None:
        self.name = name
        self.height = height
        self.age_days = age
        self.initial_height = height

    def show(self) -> None:
        print(f"{self.name} Height: {self.height}cm,\
 Age: {self.age_days} Days old")

    def grow(self) -> None:
        if (self.name == "Papoila"):
            self.height += 0.5
        elif (self.name == "Girassol"):
            self.height += 7.5
        elif (self.name == "Cannabis"):
            self.height += 3.0
        elif (self.name == "Bonsai"):
            self.height += 1.0
        elif (self.name == "Margarida"):
            self.height += 0.5

    def age(self) -> None:
        self.age_days += 1


def main() -> None:
    bonsai = Plant("Bonsai", 100, 750)
    margarida = Plant("Margarida", 25, 12)
    papoila = Plant("Papoila", 3.2, 1)
    girassol = Plant("Girassol", 5.6, 3)
    cannabis = Plant("Cannabis", 33, 75)
    print("======== Plant Factory Inventory ========", end="\n")
    bonsai.show()
    margarida.show()
    papoila.show()
    girassol.show()
    cannabis.show()
    print("==========================================")
    print("## Plant Aging ##")
    for day in range(1, 8):
        print(f"=== Day {day} ===")
        bonsai.grow()
        margarida.grow()
        papoila.grow()
        girassol.grow()
        cannabis.grow()
        bonsai.age()
        margarida.age()
        papoila.age()
        girassol.age()
        cannabis.age()
        bonsai.show()
        margarida.show()
        papoila.show()
        girassol.show()
        cannabis.show()
    print("=========================================")
    print("\nThat's It,Hope U Enjoyed! :)")
    print(f"7 days Growth:\
 Bonsai: {round(bonsai.height - bonsai.initial_height, 3)} cm,\
 Margarida: {round(margarida.height - margarida.initial_height, 3)}\
 cm, Papoila: {round(papoila.height - papoila.initial_height, 3)} cm,\
 Girassol: {round(girassol.height - girassol.initial_height, 3)} cm,\
 Cannabis: {round(cannabis.height - cannabis.initial_height, 3)} cm")


if __name__ == "__main__":
    main()
