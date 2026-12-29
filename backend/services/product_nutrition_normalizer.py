from typing import Any


def _get_value(nutriments: dict[str, Any], key: str):
    """
    Get a nutrient value from Open Food Facts.

    Prefer the explicit _100g value because FoodLens
    analyzes nutrition on a per-100g basis.
    """
    value = nutriments.get(f"{key}_100g")

    if value is None:
        value = nutriments.get(key)

    return value


def normalize_product_nutrition(nutriments: dict[str, Any]) -> dict[str, Any]:
    """
    Convert Open Food Facts nutrition data into
    FoodLens' normalized nutrition structure.
    """

    sodium_g = _get_value(nutriments, "sodium")

    # Open Food Facts can report sodium in grams.
    # FoodLens stores sodium in milligrams.
    sodium_mg = None

    if sodium_g is not None:
        sodium_mg = round(float(sodium_g) * 1000, 2)

    return {
        "energy_kcal": _get_value(nutriments, "energy-kcal"),
        "protein_g": _get_value(nutriments, "proteins"),
        "carbohydrates_g": _get_value(nutriments, "carbohydrates"),
        "total_sugar_g": _get_value(nutriments, "sugars"),
        "added_sugar_g": _get_value(nutriments, "added-sugars"),
        "fat_g": _get_value(nutriments, "fat"),
        "saturated_fat_g": _get_value(nutriments, "saturated-fat"),
        "trans_fat_g": _get_value(nutriments, "trans-fat"),
        "fiber_g": _get_value(nutriments, "fiber"),
        "sodium_mg": sodium_mg,
    }