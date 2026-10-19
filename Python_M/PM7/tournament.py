from ex0 import AquaFactory
from ex0 import CreatureFactory
from ex0 import FlameFactory
from ex1 import HealingCreatureFactory
from ex1 import TransformCreatureFactory
from ex2 import AggressiveStrategy
from ex2 import BattleStrategy
from ex2 import DefensiveStrategy
from ex2 import InvalidStrategyError
from ex2 import NormalStrategy

Opponent = tuple[CreatureFactory, BattleStrategy]


def get_opponent_label(opponent: Opponent) -> str:
    factory, strategy = opponent
    creature = factory.create_base()

    if isinstance(strategy, NormalStrategy):
        return f"{creature.name}+Normal"

    if isinstance(strategy, DefensiveStrategy):
        return "Healing+Defensive"

    if isinstance(strategy, AggressiveStrategy):
        if strategy.is_valid(creature):
            return "Transform+Aggressive"
        return f"{creature.name}+Aggressive"

    return f"{creature.name}+Unknown"


def print_tournament_title(title: str, opponents: list[Opponent]) -> None:
    labels = [
        get_opponent_label(opponent)
        for opponent in opponents
    ]

    print(title)
    print(f"[ ({'), ('.join(labels)}) ]")


def battle(first: Opponent, second: Opponent) -> None:
    first_factory, first_strategy = first
    second_factory, second_strategy = second

    first_creature = first_factory.create_base()
    second_creature = second_factory.create_base()

    print("* Battle *")
    print(first_creature.describe())
    print("vs.")
    print(second_creature.describe())
    print("now fight!")

    for action in first_strategy.act(first_creature):
        print(action)

    for action in second_strategy.act(second_creature):
        print(action)


def tournament(opponents: list[Opponent]) -> None:
    print("*** Tournament ***")
    print(f"{len(opponents)} opponents involved")

    try:
        for first_index in range(len(opponents)):
            for second_index in range(first_index + 1, len(opponents)):
                battle(opponents[first_index], opponents[second_index])
    except InvalidStrategyError as error:
        print(f"Battle error, aborting tournament: {error}")


def main() -> None:
    normal = NormalStrategy()
    defensive = DefensiveStrategy()
    aggressive = AggressiveStrategy()

    tournament_0 = [
        (FlameFactory(), normal),
        (HealingCreatureFactory(), defensive),
    ]
    print_tournament_title("Tournament 0 (basic)", tournament_0)
    tournament(tournament_0)

    tournament_1 = [
        (FlameFactory(), aggressive),
        (HealingCreatureFactory(), defensive),
    ]
    print_tournament_title("Tournament 1 (error)", tournament_1)
    tournament(tournament_1)

    tournament_2 = [
        (AquaFactory(), normal),
        (HealingCreatureFactory(), defensive),
        (TransformCreatureFactory(), aggressive),
    ]
    print_tournament_title("Tournament 2 (multiple)", tournament_2)
    tournament(tournament_2)


main()
