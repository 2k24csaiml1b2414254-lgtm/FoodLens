from services.nutrition_ai_extractor import (
    extract_nutrition_from_ocr
)

from services.nutrition_converter import (
    convert_ai_result_to_nutrition
)


sample_ocr = """
NUTRITIONAL INFORMATION

Serving Size: 30 g
Servings Per Pack: About 2

Per 100g | Per Serving

Energy (kcal) | 536 | 161
Protein (g) | 65 | 20
Carbohydrate (g) | 530 | 159
Total Sugars (g) | 05 | 02
Added Sugars (g) | 00 | 00
Total Fat (g) | 340 | 102
Saturated Fat (g) | 140 | 42
Trans Fat (g) | 01 | 00
Dietary Fibre (g) | 40 | 12
Sodium (mg) | 680 | 204
"""


ai_result = extract_nutrition_from_ocr(
    sample_ocr
)


nutrition = convert_ai_result_to_nutrition(
    ai_result
)


print()
print("========== FINAL NUTRITION ==========")
print()

print(nutrition.model_dump())

print()
print("=====================================")