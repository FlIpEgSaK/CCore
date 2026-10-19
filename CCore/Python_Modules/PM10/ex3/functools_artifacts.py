import operator
from collections.abc import Callable
from functools import lru_cache, partial, reduce, singledispatch
from typing import Any


Enchantment = Callable[[str], str]
BaseEnchantment = Callable[[int, str, str], str]


def spell_reducer(spells: list[int], operation: str) -> int:
    if len(spells) == 0:
        return 0

    operations = {
        "add": operator.add,
        "multiply": operator.mul,
        "max": lambda left, right: max(left, right),
        "min": lambda left, right: min(left, right),
    }

    if operation not in operations:
        raise ValueError(f"Unknown operation: {operation}")

    return reduce(operations[operation], spells)


def partial_enchanter(
    base_enchantment: BaseEnchantment,
) -> dict[str, Enchantment]:
    return {
        "fire": partial(base_enchantment, 50, "Fire"),
        "ice": partial(base_enchantment, 50, "Ice"),
        "lightning": partial(base_enchantment, 50, "Lightning"),
    }


@lru_cache
def memoized_fibonacci(n: int) -> int:
    if n < 0:
        raise ValueError("Fibonacci number cannot be negative")

    if n <= 1:
        return n

    return memoized_fibonacci(n - 1) + memoized_fibonacci(n - 2)


def spell_dispatcher() -> Callable[[Any], str]:
    @singledispatch
    def dispatch_spell(spell: Any) -> str:
        return "Unknown spell type"

    @dispatch_spell.register
    def _(spell: int) -> str:
        return f"Damage spell: {spell} damage"

    @dispatch_spell.register
    def _(spell: str) -> str:
        return f"Enchantment: {spell}"

    @dispatch_spell.register
    def _(spell: list) -> str:
        return f"Multi-cast: {len(spell)} spells"

    return dispatch_spell


def base_enchantment(power: int, element: str, target: str) -> str:
    return f"{element} enchantment empowers {target} with {power} power"


def main() -> None:
    spells = [10, 20, 30, 40]

    print("\nTesting spell reducer...")
    print(f"Sum: {spell_reducer(spells, 'add')}")
    print(f"Product: {spell_reducer(spells, 'multiply')}")
    print(f"Max: {spell_reducer(spells, 'max')}")
    print(f"Min: {spell_reducer(spells, 'min')}")

    print("\nTesting partial enchanter...")
    enchantments = partial_enchanter(base_enchantment)
    print(enchantments["fire"]("Fire Staff"))
    print(enchantments["ice"]("Shield"))
    print(enchantments["lightning"]("Staff"))

    print("\nTesting memoized fibonacci...")
    print(f"Fib(0): {memoized_fibonacci(0)}")
    print(f"Fib(1): {memoized_fibonacci(1)}")
    print(f"Fib(10): {memoized_fibonacci(10)}")
    print(f"Fib(15): {memoized_fibonacci(15)}")
    print(f"Cache info: {memoized_fibonacci.cache_info()}")

    print("\nTesting spell dispatcher...")
    dispatcher = spell_dispatcher()
    print(dispatcher(42))
    print(dispatcher("fireball"))
    print(dispatcher(["fireball", "heal", "shield"]))
    print(dispatcher(3.14))


if __name__ == "__main__":
    main()
