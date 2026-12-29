from services.consumption_service import (
    calculate_consumption_projection
)


nutrition_per_serving = {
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
}


result = calculate_consumption_projection(
    servings_per_pack=2,
    packs_purchased=3,
    servings_per_day=1,
    nutrition_per_serving=nutrition_per_serving
)


print()
print("========== CONSUMPTION PROJECTION ==========")
print()

print(
    "Packs purchased:",
    result["packs_purchased"]
)

print(
    "Servings per pack:",
    result["servings_per_pack"]
)

print(
    "Servings per day:",
    result["servings_per_day"]
)

print(
    "Total servings:",
    result["total_servings"]
)

print(
    "Estimated duration:",
    result["estimated_days"],
    "days"
)

print()
print("----- Daily Nutrient Exposure -----")

for nutrient, value in result["daily_nutrients"].items():
    print(
        f"{nutrient}: {value}"
    )

print()
print("----- Total Nutrient Exposure -----")

for nutrient, value in result["total_nutrients"].items():
    print(
        f"{nutrient}: {value}"
    )

print()
print("=============================================")