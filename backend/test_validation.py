from models.nutrition_schema import (
    NutritionData,
    NutrientValues
)

from services.nutrition_validation_service import (
    validate_nutrition_data
)


nutrition = NutritionData(

    serving_size_g=30,

    servings_per_pack=2,

    per_100g=NutrientValues(
        protein_g=6.5,
        fiber_g=4.0,
        sodium_mg=680
    ),

    per_serving=NutrientValues(
        protein_g=2.0,
        fiber_g=1.2,
        sodium_mg=204
    )
)


result = validate_nutrition_data(
    nutrition
)


print("\n========== VALIDATION RESULT ==========\n")

for nutrient, validation in result.items():

    if validation["actual_per_serving"] is not None:

        print(
            f"{nutrient}: "
            f"{validation}"
        )

print("\n=======================================\n")