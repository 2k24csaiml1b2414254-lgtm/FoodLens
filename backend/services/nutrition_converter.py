from models.nutrition_schema import NutritionData, NutrientValues


SUPPORTED_NUTRIENTS = {
    "energy_kcal",
    "protein_g",
    "carbohydrates_g",
    "total_sugar_g",
    "added_sugar_g",
    "fat_g",
    "saturated_fat_g",
    "trans_fat_g",
    "fiber_g",
    "sodium_mg",
}


def convert_ai_result_to_nutrition(
    ai_result: dict
) -> NutritionData:

    serving_size = ai_result.get("serving_size_g")

    if serving_size is None:
        raise ValueError(
            "Serving size could not be determined."
        )

    per_100g = NutrientValues()
    per_serving = NutrientValues()

    for nutrient_data in ai_result.get("nutrients", []):

        nutrient = nutrient_data.get("nutrient")

        if nutrient not in SUPPORTED_NUTRIENTS:
            continue

        value_100g = nutrient_data.get("per_100g")
        value_serving = nutrient_data.get("per_serving")

        setattr(
            per_100g,
            nutrient,
            value_100g
        )

        setattr(
            per_serving,
            nutrient,
            value_serving
        )

    return NutritionData(
        serving_size_g=float(serving_size),

        servings_per_pack=(
            float(ai_result["servings_per_pack"])
            if ai_result.get("servings_per_pack") is not None
            else None
        ),

        per_100g=per_100g,

        per_serving=per_serving
    )