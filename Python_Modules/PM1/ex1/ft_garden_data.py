class Plant:
    def __init__(self, name: str, height: float, age: int) -> None:
        self.name = name
        self.height = height
        self.age = age

    def show(self) -> None:
        print(f"{self.name} Height: {self.height}cm,\
 Age: {self.age} days old")


Plants: list[Plant] = []
papoila = Plant("Papoila", 3.2, 1)
girassol = Plant("Girassol", 5.6, 3)
cannabis = Plant("Cannabis", 2.1, 12)

Plants.extend([papoila, girassol, cannabis])
print("=== Garden Plant Registry ===")
for plant in Plants:
    plant.show()
