import re
from typing import Any


def normalize_ingredient_name(name: str | None) -> str | None:
    """
    Clean an ingredient name without changing
    its actual meaning.
    """

    if not name:
        return None

    normalized = name.strip()

    # Remove repeated whitespace
    normalized = re.sub(r"\s+", " ", normalized)

    # Remove unnecessary spaces before/after parentheses
    normalized = re.sub(r"\s+\(", " (", normalized)
    normalized = re.sub(r"\(\s+", "(", normalized)
    normalized = re.sub(r"\s+\)", ")", normalized)

    return normalized


def normalize_additive_code(
    additive_code: str | None
) -> str | None:
    """
    Normalize additive codes such as:
    INS 319
    ins319
    INS-319
    """

    if not additive_code:
        return None

    code = additive_code.strip().upper()

    match = re.search(
        r"INS[\s\-]*(\d+)",
        code
    )

    if not match:
        return None

    return f"INS {match.group(1)}"


def normalize_ingredients(
    ai_result: dict[str, Any]
) -> dict[str, Any]:
    """
    Convert raw AI ingredient extraction into
    clean structured data.

    This function does not make health judgments.
    """

    normalized_ingredients = []

    for ingredient in ai_result.get("ingredients", []):

        raw_name = ingredient.get("name")
        raw_code = ingredient.get("additive_code")

        name = normalize_ingredient_name(
            raw_name
        )

        additive_code = normalize_additive_code(
            raw_code
        )

        if not name:
            continue

        normalized_ingredients.append({
            "name": name,
            "additive_code": additive_code,
            "confidence": ingredient.get(
                "confidence"
            )
        })

    return {
        "ingredients": normalized_ingredients,
        "overall_confidence": ai_result.get(
            "overall_confidence",
            0.0
        ),
        "needs_review": ai_result.get(
            "needs_review",
            False
        )
    }