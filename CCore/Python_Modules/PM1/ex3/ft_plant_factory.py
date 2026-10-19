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

    def show(self) -> None:
        print(f"Created: {self.name}\
 Height: {self.height}cm Age: {self.age_days} Days old")


def main() -> None:
    bonsai = Plant("Bonsai", 100, 750)
    margarida = Plant("Margarida", 25, 12)
    papoila = Plant("Papoila", 3.2, 1)
    girassol = Plant("Girassol", 5.6, 3)
    cannabis = Plant("Cannabis", 33, 75)
    print("======== Plant Factory Showroom ========", end="\n")
    bonsai.show()
    margarida.show()
    papoila.show()
    girassol.show()
    cannabis.show()
    print("==========================================")
    print("\nThat's It,Hope U Enjoyed! :)")


if __name__ == "__main__":
    main()
