def validate_ingredients(ingredients: str) -> str:
    from .light_spellbook import light_spell_allowed_ingredients

    lower_ingredients = ingredients.lower()
    allowed_ingredients = light_spell_allowed_ingredients()

    for ingredient in allowed_ingredients:
        if ingredient in lower_ingredients:
            return f"{ingredients}- VALID"

    return f"{ingredients}- INVALID"
