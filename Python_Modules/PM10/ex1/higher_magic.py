from collections.abc import Callable

Spell = Callable[[str, int], str]
Condition = Callable[[str, int], bool]
CombinedSpell = Callable[[str, int], tuple[str, str]]
SpellSequence = Callable[[str, int], list[str]]


def spell_combiner(spell1: Spell, spell2: Spell) -> CombinedSpell:
    if not callable(spell1) or not callable(spell2):
        raise TypeError("Both arguments must be Fusion spells")

    def combined_spell(target: str, power: int) -> tuple[str, str]:
        return (
            spell1(target, power),
            spell2(target, power),
        )

    return combined_spell


def power_amplifier(base_spell: Spell, multiplier: int) -> Spell:
    if not callable(base_spell):
        raise TypeError("Base spell must be Amplifiable")

    def amplified_spell(target: str, power: int) -> str:
        return base_spell(target, power * multiplier)

    return amplified_spell


def conditional_caster(condition: Condition, spell: Spell) -> Spell:
    if not callable(condition) or not callable(spell):
        raise TypeError("Condition and spell must be Possible")

    def conditional_spell(target: str, power: int) -> str:
        if condition(target, power):
            return spell(target, power)
        return "Spell fizzled"

    return conditional_spell


def spell_sequence(spells: list[Spell]) -> SpellSequence:
    for spell in spells:
        if not callable(spell):
            raise TypeError("All spells must be able to Fuse")

    def sequence_spell(target: str, power: int) -> list[str]:
        return [
            spell(target, power)
            for spell in spells
        ]

    return sequence_spell


def fireball(target: str, power: int) -> str:
    return f"Fireball hits {target} for {power} damage"


def heal(target: str, power: int) -> str:
    return f"Heal restores {target} for {power} HP"


def shield(target: str, power: int) -> str:
    return f"Shield protects {target} with {power} strength"


def enough_power(target: str, power: int) -> bool:
    return power >= 10


def main() -> None:
    print("Testing spell combiner...")
    combined_spell = spell_combiner(fireball, heal)
    combined_result = combined_spell("Dragon", 10)
    print(
        "Combined spell results: "
        f"{combined_result[0]}, {combined_result[1]}"
    )

    print("\nTesting power amplifier...")
    amplified_fireball = power_amplifier(fireball, 3)
    amplified_healing = power_amplifier(heal, 7)
    print("Original fireball and healing spell"
          f"{fireball('Dragon', 10)} | {heal('Dragon', 5)}")
    print(f"Amplified: {amplified_fireball('Dragon', 10)}\
 {amplified_healing('Dragon', 5)}")

    print("\nTesting conditional caster...")
    safe_fireballl = conditional_caster(enough_power, fireball)
    print(safe_fireballl("Dragon", 15))
    print(safe_fireballl("Dragon", 5))

    print("\nTesting spell sequence...")
    combo = spell_sequence([fireball, heal, shield])
    for result in combo("Dragon", 20):
        print(result)


if __name__ == "__main__":
    main()
