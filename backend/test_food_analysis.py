from models.nutrition_schema import (
    NutritionData,
    NutrientValues
)

from services.food_analysis_service import (
    analyze_food_for_user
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


references = {

    "protein": {
        "target": 34.86,
        "unit": "g/day"
    },

    "fiber": {
        "target": 40,
        "unit": "g/day"
    },

    "sodium": {
        "target": 2000,
        "unit": "mg/day"
    }
}


result = analyze_food_for_user(
    nutrition,
    references
)


print(result)