import sys


inventory: dict[str, int] = {}

print("=== Inventory System Analysis ===")

i = 1
while i < len(sys.argv):
    arg = sys.argv[i]
    parts = arg.split(":")

    if len(parts) != 2:
        print(f"Error - invalid parameter '{arg}'")
    else:
        item = parts[0]
        quantity_text = parts[1]

        if item in inventory:
            print(f"Only added the first '{item}' input - discarding other(s)")
        else:
            try:
                quantity = int(quantity_text)
                if quantity < 0:
                    raise ValueError("Are u trynna remove from the Inventory?")
                inventory[item] = quantity
            except ValueError as error:
                print(f"Quantity error for '{item}': {error}")

    i = i + 1

print(f"Got inventory: {inventory}")

items = list(inventory.keys())
quantities = list(inventory.values())

print(f"Item list: {items}")

if len(items) == 0:
    print("No valid items in inventory.")
else:
    total = sum(quantities)

    print(f"Total quantity of the {len(items)} items: {total}")

    if total == 0:
        print("Cannot accept 0 quantities of something")
    i = 0
    while i < len(items):
        item = items[i]
        quantity = inventory[item]
        percentage = round((quantity / total) * 100, 1)

        print(f"Item {item} represents {percentage}%")
        i = i + 1

    most_item = items[0]
    least_item = items[0]

    i = 1
    while i < len(items):
        item = items[i]

        if inventory[item] > inventory[most_item]:
            most_item = item

        if inventory[item] < inventory[least_item]:
            least_item = item

        i = i + 1

    print(
        f"Item most abundant: {most_item} "
        f"with quantity {inventory[most_item]}"
    )
    print(
        f"Item least abundant: {least_item} "
        f"with quantity {inventory[least_item]}"
    )

    inventory.update({"magic_item": 1})
    print(f"Updated inventory: {inventory}")

print("Simple but accurate with the subject example")
