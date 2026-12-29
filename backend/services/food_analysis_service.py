from models.nutrition_schema import NutritionData


def calculate_percentage(
    food_value: float | None,
    reference_value: float | None
):
    """
    Calculate what percentage of the daily
    reference value is provided by the food.
    """

    if food_value is None:
        return None

    if reference_value is None:
        return None

    if reference_value <= 0:
        return None

    percentage = (
        food_value / reference_value
    ) * 100

    return round(percentage, 2)


def analyze_food_for_user(
    nutrition: NutritionData,
    references: dict
):
    """
    Compare the food's per-serving nutrition
    against the user's nutrient references.
    """

    per_serving = nutrition.per_serving

    result = {}

    # =========================
    # PROTEIN
    # =========================

    if "protein" in references:

        reference = references["protein"]

        result["protein"] = {
            "food_amount": per_serving.protein_g,
            "food_unit": "g",
            "daily_reference": reference["target"],
            "daily_reference_unit": reference["unit"],
            "percentage": calculate_percentage(
                per_serving.protein_g,
                reference["target"]
            )
        }

    # =========================
    # FIBER
    # =========================

    if "fiber" in references:

        reference = references["fiber"]

        result["fiber"] = {
            "food_amount": per_serving.fiber_g,
            "food_unit": "g",
            "daily_reference": reference["target"],
            "daily_reference_unit": reference["unit"],
            "percentage": calculate_percentage(
                per_serving.fiber_g,
                reference["target"]
            )
        }

    # =========================
    # SODIUM
    # =========================

    if "sodium" in references:

        reference = references["sodium"]

        result["sodium"] = {
            "food_amount": per_serving.sodium_mg,
            "food_unit": "mg",
            "daily_reference": reference["target"],
            "daily_reference_unit": reference["unit"],
            "percentage": calculate_percentage(
                per_serving.sodium_mg,
                reference["target"]
            )
        }

    return result