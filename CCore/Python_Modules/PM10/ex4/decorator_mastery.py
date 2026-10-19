import time
from collections.abc import Callable
from functools import wraps


SpellFunction = Callable[..., str]
Decorator = Callable[[SpellFunction], SpellFunction]


def spell_timer(func: SpellFunction) -> SpellFunction:
    @wraps(func)
    def wrapper(*args: object, **kwargs: object) -> str:
        start_time = time.perf_counter()
        print(f"Casting {func.__name__}...")

        result = func(*args, **kwargs)

        end_time = time.perf_counter()
        elapsed_time = end_time - start_time
        print(f"Spell completed in {elapsed_time:.3f} seconds")

        return result

    return wrapper


def power_validator(min_power: int) -> Decorator:
    def decorator(func: SpellFunction) -> SpellFunction:
        @wraps(func)
        def wrapper(*args: object, **kwargs: object) -> str:
            power = kwargs.get("power")

            if power is None and len(args) > 0:
                power = args[-1]

            if not isinstance(power, int) or power < min_power:
                return "Insufficient power for this spell"

            return func(*args, **kwargs)

        return wrapper

    return decorator


def retry_spell(max_attempts: int) -> Decorator:
    def decorator(func: SpellFunction) -> SpellFunction:
        @wraps(func)
        def wrapper(*args: object, **kwargs: object) -> str:
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception:
                    if attempt < max_attempts:
                        print(
                            "Spell failed, retrying... "
                            f"(attempt {attempt}/{max_attempts})"
                        )

            return (
                "Spell casting failed after "
                f"{max_attempts} attempts"
            )

        return wrapper

    return decorator


class MageGuild:
    @staticmethod
    def validate_mage_name(name: str) -> bool:
        return len(name) >= 3 and all(
            char.isalpha() or char == " "
            for char in name
        )

    @power_validator(10)
    def cast_spell(self, spell_name: str, power: int) -> str:
        return f"Successfully cast {spell_name} with {power} power"


@spell_timer
def fireball() -> str:
    time.sleep(0.142)
    return "Fireball cast!"


@retry_spell(3)
def unstable_spell() -> str:
    raise RuntimeError("The spell exploded")


@power_validator(10)
def lightning(spell_name: str, power: int) -> str:
    return f"Successfully cast {spell_name} with {power} power"


def main() -> None:
    print("Testing spell timer...")
    result = fireball()
    print(f"Result: {result}")

    print("\nTesting retrying spell...")
    print(unstable_spell())

    print("\nTesting standalone power validator...")
    print(lightning("Thunderbolt", 15))
    print(lightning("Thunderbolt", 5))

    print("\nTesting MageGuild...")
    guild = MageGuild()
    print(MageGuild.validate_mage_name("Gandalf"))
    print(MageGuild.validate_mage_name("X1"))
    print(guild.cast_spell("Lightning", 15))
    print(guild.cast_spell("Lightning", 5))


if __name__ == "__main__":
    main()
