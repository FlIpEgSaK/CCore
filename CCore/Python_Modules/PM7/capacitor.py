from ex1 import HealingCreatureFactory
from ex1 import TransformCreatureFactory


def test_healing_factory(factory: HealingCreatureFactory) -> None:
    base_creature = factory.create_base()
    evolved_creature = factory.create_evolved()

    print("Testing Creature with healing capability")
    print("base:")
    print(base_creature.describe())
    print(base_creature.attack())
    print(base_creature.heal())

    print("evolved:")
    print(evolved_creature.describe())
    print(evolved_creature.attack())
    print(evolved_creature.heal())


def test_transform_factory(factory: TransformCreatureFactory) -> None:
    base_creature = factory.create_base()
    evolved_creature = factory.create_evolved()

    print("Testing Creature with transform capability")
    print("base:")
    print(base_creature.describe())
    print(base_creature.attack())
    print(base_creature.transform())
    print(base_creature.attack())
    print(base_creature.revert())

    print("evolved:")
    print(evolved_creature.describe())
    print(evolved_creature.attack())
    print(evolved_creature.transform())
    print(evolved_creature.attack())
    print(evolved_creature.revert())


def main() -> None:
    healing_factory = HealingCreatureFactory()
    transform_factory = TransformCreatureFactory()

    test_healing_factory(healing_factory)
    test_transform_factory(transform_factory)


main()
