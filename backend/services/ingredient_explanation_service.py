from typing import Any


def build_additive_explanation(
    ingredient: dict[str, Any]
) -> dict[str, Any]:
    """
    Build a transparent explanation from the
    reference data already attached to an ingredient.

    This function does not make a health judgment.
    """

    additive_code = ingredient.get(
        "additive_code"
    )

    reference = ingredient.get(
        "reference"
    )

    # No additive detected
    if not additive_code:
        return {
            "ingredient": ingredient.get("name"),
            "additive_code": None,
            "has_reference": False,
            "explanation": None
        }

    # Additive detected but no reference exists
    if not reference:
        return {
            "ingredient": ingredient.get("name"),
            "additive_code": additive_code,
            "has_reference": False,
            "explanation": (
                "An additive code was detected, but "
                "FoodLens does not currently have a "
                "verified reference record for it."
            )
        }

    official_name = reference.get(
        "official_name"
    )

    synonym = reference.get(
        "synonym"
    )

    functional_class = reference.get(
        "functional_class"
    )

    description = reference.get(
        "description"
    )

    authority = reference.get(
        "authority"
    )

    source_year = reference.get(
        "source_year"
    )

    return {
        "ingredient": ingredient.get("name"),
        "additive_code": additive_code,
        "has_reference": True,
        "official_name": official_name,
        "synonym": synonym,
        "functional_class": functional_class,
        "description": description,
        "evidence": {
            "authority": authority,
            "source_year": source_year,
            "source_url": reference.get(
                "source_url"
            )
        }
    }


def build_ingredient_explanations(
    ingredients: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """
    Build explanations for all extracted ingredients.
    """

    explanations = []

    for ingredient in ingredients:

        explanation = build_additive_explanation(
            ingredient
        )

        explanations.append(
            explanation
        )

    return explanations