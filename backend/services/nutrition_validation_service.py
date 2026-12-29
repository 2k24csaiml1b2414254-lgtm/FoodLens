from models.nutrition_schema import NutritionData


def calculate_expected_per_serving(
    per_100g: float | None,
    serving_size_g: float | None
):
    """
    Convert a per-100g value into an expected
    per-serving value.
    """

    if per_100g is None:
        return None

    if serving_size_g is None:
        return None

    return (
        per_100g * serving_size_g / 100
    )


def calculate_error(
    expected: float | None,
    actual: float | None
):
    """
    Calculate the difference between expected and
    label-reported per-serving values.

    Small nutrient values may differ because food
    labels commonly round displayed values.
    """

    if expected is None or actual is None:
        return None

    if expected == 0:
        return 0 if actual == 0 else None

    absolute_difference = abs(actual - expected)

    # Small values can be affected significantly
    # by normal label rounding.
    if expected < 1 and absolute_difference <= 0.051:
        return 0.0

    error = (
        absolute_difference
        / abs(expected)
    ) * 100

    return round(error, 2)


def validate_nutrient(
    per_100g: float | None,
    per_serving: float | None,
    serving_size_g: float | None
):
    """
    Validate whether per-100g and per-serving
    values are mathematically consistent.
    """

    expected = calculate_expected_per_serving(
        per_100g,
        serving_size_g
    )

    error = calculate_error(
        expected,
        per_serving
    )

    if error is None:
        status = "insufficient_data"

    elif error <= 5:
        status = "valid"

    elif error <= 15:
        status = "warning"

    else:
        status = "suspicious"

    return {
        "expected_per_serving": (
            round(expected, 2)
            if expected is not None
            else None
        ),
        "actual_per_serving": per_serving,
        "error_percent": error,
        "status": status
    }


def validate_nutrition_data(
    nutrition: NutritionData
):

    serving_size = nutrition.serving_size_g

    per_100g = nutrition.per_100g
    per_serving = nutrition.per_serving

    results = {}

    nutrients = {
        "energy_kcal": (
            per_100g.energy_kcal,
            per_serving.energy_kcal
        ),

        "protein_g": (
            per_100g.protein_g,
            per_serving.protein_g
        ),

        "carbohydrates_g": (
            per_100g.carbohydrates_g,
            per_serving.carbohydrates_g
        ),

        "total_sugar_g": (
            per_100g.total_sugar_g,
            per_serving.total_sugar_g
        ),

        "added_sugar_g": (
            per_100g.added_sugar_g,
            per_serving.added_sugar_g
        ),

        "fat_g": (
            per_100g.fat_g,
            per_serving.fat_g
        ),

        "saturated_fat_g": (
            per_100g.saturated_fat_g,
            per_serving.saturated_fat_g
        ),

        "trans_fat_g": (
            per_100g.trans_fat_g,
            per_serving.trans_fat_g
        ),

        "fiber_g": (
            per_100g.fiber_g,
            per_serving.fiber_g
        ),

        "sodium_mg": (
            per_100g.sodium_mg,
            per_serving.sodium_mg
        )
    }

    for nutrient, values in nutrients.items():

        results[nutrient] = validate_nutrient(
            per_100g=values[0],
            per_serving=values[1],
            serving_size_g=serving_size
        )

    return results