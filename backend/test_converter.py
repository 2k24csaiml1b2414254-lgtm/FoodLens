from services.nutrition_ai_extractor import (
    extract_nutrition_from_image
)

from services.nutrition_converter import (
    convert_ai_result_to_nutrition
)


IMAGE_PATH = r"P:\Foodlens\backend\uploads\3de14717-37cd-42e8-a1f5-b45508a58eab.png"


ai_result = extract_nutrition_from_image(
    IMAGE_PATH
)

nutrition = convert_ai_result_to_nutrition(
    ai_result
)


print()
print("========== NUTRITION DATA ==========")
print()

print("Serving size:", nutrition.serving_size_g, "g")
print(
    "Servings per pack:",
    nutrition.servings_per_pack
)

print()

print("----- Per 100g -----")

print("Energy:", nutrition.per_100g.energy_kcal, "kcal")
print("Protein:", nutrition.per_100g.protein_g, "g")
print(
    "Carbohydrates:",
    nutrition.per_100g.carbohydrates_g,
    "g"
)
print(
    "Total sugar:",
    nutrition.per_100g.total_sugar_g,
    "g"
)
print(
    "Added sugar:",
    nutrition.per_100g.added_sugar_g,
    "g"
)
print("Fat:", nutrition.per_100g.fat_g, "g")
print(
    "Saturated fat:",
    nutrition.per_100g.saturated_fat_g,
    "g"
)
print(
    "Trans fat:",
    nutrition.per_100g.trans_fat_g,
    "g"
)
print("Fibre:", nutrition.per_100g.fiber_g, "g")
print(
    "Sodium:",
    nutrition.per_100g.sodium_mg,
    "mg"
)

print()

print("----- Per Serving -----")

print("Energy:", nutrition.per_serving.energy_kcal, "kcal")
print("Protein:", nutrition.per_serving.protein_g, "g")
print(
    "Carbohydrates:",
    nutrition.per_serving.carbohydrates_g,
    "g"
)
print(
    "Total sugar:",
    nutrition.per_serving.total_sugar_g,
    "g"
)
print(
    "Added sugar:",
    nutrition.per_serving.added_sugar_g,
    "g"
)
print("Fat:", nutrition.per_serving.fat_g, "g")
print(
    "Saturated fat:",
    nutrition.per_serving.saturated_fat_g,
    "g"
)
print(
    "Trans fat:",
    nutrition.per_serving.trans_fat_g,
    "g"
)
print("Fibre:", nutrition.per_serving.fiber_g, "g")
print(
    "Sodium:",
    nutrition.per_serving.sodium_mg,
    "mg"
)

print()
print("====================================")