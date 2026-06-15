def artifact_sorter(artifacts: list[dict]) -> list[dict]:
    return sorted(
        artifacts,
        key=lambda artifact: artifact["power"],
        reverse=True,
    )


def power_filter(mages: list[dict], min_power: int) -> list[dict]:
    return list(
        filter(
            lambda mage: mage["power"] >= min_power,
            mages,
        )
    )


def spell_transformer(spells: list[str]) -> list[str]:
    return list(
        map(
            lambda spell: f"* {spell} *",
            spells,
        )
    )


def mage_stats(mages: list[dict]) -> dict:
    strongest_mage = max(mages, key=lambda mage: mage["power"])
    weakest_mage = min(mages, key=lambda mage: mage["power"])
    total_power = sum(map(lambda mage: mage["power"], mages))
    average_power = round(total_power / len(mages), 2)

    return {
        "max_power": strongest_mage["power"],
        "min_power": weakest_mage["power"],
        "avg_power": average_power,
    }


def main() -> None:
    artifacts = [
        {"name": "Crown", "power": 70, "type": "Royalty Pack"},
        {"name": "Wind Staff", "power": 63, "type": "Magic Stick"},
        {"name": "Fire Staff", "power": 82, "type": "Magic Stick"},
        {"name": "Water Staff", "power": 72, "type": "Magic Stick"},
        {"name": "Earth Staff", "power": 86, "type": "Magic Stick"},
        {"name": "Atom Staff", "power": 99, "type": "Magic Stick"},
        {"name": "The Cross", "power": 100, "type": "Uncrafted"},
    ]
    mages = [
        {"name": "Killua", "power": 82, "element": "Electricity"},
        {"name": "Fireboy", "power": 89, "element": "Fire"},
        {"name": "Watergirl", "power": 97, "element": "Water"},
        {"name": "Kikas", "power": 99, "element": "Dark Matter"},
        {"name": "Gon", "power": 88, "element": "Earth"},
        {"name": "Hisoka", "power": 89, "element": "Magic"},
        {"name": "Escanor", "power": 98, "element": "Sun"},
    ]

    spells = [
        "Obey",
        "Tornado",
        "Eruption",
        "Tsunami",
        "Bigger Bang",
        "SplitEarth",
        "The Return",
        ]

    sorted_artifacts = artifact_sorter(artifacts)
    transformed_spells = spell_transformer(spells)
    power_mages = power_filter(mages, 90)
    stats = mage_stats(mages)

    print("Testing artifact sorter...\n")
    print(
        f"{sorted_artifacts[0]['name']} "
        f"({sorted_artifacts[0]['power']} power) comes before "
        f"{sorted_artifacts[1]['name']} "
        f"({sorted_artifacts[1]['power']} power)"
    )

    print("Testing spell transformer...")
    print(" ".join(transformed_spells))

    print("Testing power filter...")
    for mage in power_mages:
        print(f"{mage['name']} has {mage['power']} power")

    print("Testing mage stats...")
    print(f"Max power: {stats['max_power']}")
    print(f"Min power: {stats['min_power']}")
    print(f"Average power: {stats['avg_power']}")


if __name__ == "__main__":
    main()
