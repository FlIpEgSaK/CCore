from .dark_spellbook import dark_spell_allowed_ingredients


def validate_ingredients(ingredients: str) -> str:
    lower_ingredients = ingredients.lower()
    allowed_ingredients = dark_spell_allowed_ingredients()

    for ingredient in allowed_ingredients:
        if ingredient in lower_ingredients:
            return f"{ingredients}- VALID"

    return f"{ingredients}- INVALID"
