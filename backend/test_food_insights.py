from services.food_insight_service import (
    build_food_insights
)


personalized_analysis = {
    "protein": {
        "food_amount": 2.0,
        "food_unit": "g",
        "daily_reference": 37.35,
        "daily_reference_unit": "g/day",
        "percentage": 5.35
    },

    "fiber": {
        "food_amount": 1.2,
        "food_unit": "g",
        "daily_reference": 40.0,
        "daily_reference_unit": "g/day",
        "percentage": 3.0
    },

    "sodium": {
        "food_amount": 204,
        "food_unit": "mg",
        "daily_reference": 2000.0,
        "daily_reference_unit": "mg/day",
        "percentage": 10.2
    }
}


consumption_projection = {
    "packs_purchased": 1,
    "servings_per_pack": 2,
    "servings_per_day": 1,
    "total_servings": 2,
    "estimated_days": 2,

    "daily_nutrients": {
        "energy_kcal": 161,
        "protein_g": 2.0,
        "carbohydrates_g": 15.9,
        "total_sugar_g": 0.2,
        "added_sugar_g": 0.0,
        "fat_g": 10.2,
        "saturated_fat_g": 4.2,
        "trans_fat_g": 0.0,
        "fiber_g": 1.2,
        "sodium_mg": 204
    },

    "total_nutrients": {
        "energy_kcal": 322,
        "protein_g": 4.0,
        "carbohydrates_g": 31.8,
        "total_sugar_g": 0.4,
        "added_sugar_g": 0.0,
        "fat_g": 20.4,
        "saturated_fat_g": 8.4,
        "trans_fat_g": 0.0,
        "fiber_g": 2.4,
        "sodium_mg": 408
    }
}


result = build_food_insights(
    personalized_analysis=personalized_analysis,
    consumption_projection=consumption_projection
)


print()
print("========== FOODLENS INSIGHTS ==========")
print()

for insight in result["insights"]:
    print(
        f"[{insight['type']}]"
    )
    print(
        insight["message"]
    )
    print()


print("----- Total Exposure -----")

for nutrient, amount in result["total_exposure"].items():
    print(
        f"{nutrient}: {amount}"
    )

print()
print("========================================")