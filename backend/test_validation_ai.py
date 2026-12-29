from services.nutrition_ai_extractor import (
    extract_nutrition_from_image
)

from services.nutrition_converter import (
    convert_ai_result_to_nutrition
)

from services.nutrition_validation_service import (
    validate_nutrition_data
)


IMAGE_PATH = r"P:\Foodlens\backend\uploads\3de14717-37cd-42e8-a1f5-b45508a58eab.png"


# 1. Extract nutrition from image
ai_result = extract_nutrition_from_image(
    IMAGE_PATH
)


# 2. Convert AI result into NutritionData
nutrition = convert_ai_result_to_nutrition(
    ai_result
)


# 3. Validate the nutrition values
validation = validate_nutrition_data(
    nutrition
)


print()
print("========== FOODLENS VALIDATION ==========")
print()

for nutrient, result in validation.items():

    print(f"{nutrient}:")
    print(
        f"  Expected per serving: "
        f"{result['expected_per_serving']}"
    )
    print(
        f"  Actual per serving: "
        f"{result['actual_per_serving']}"
    )
    print(
        f"  Error: "
        f"{result['error_percent']}%"
    )
    print(
        f"  Status: "
        f"{result['status']}"
    )
    print()


print("==========================================")