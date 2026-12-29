from services.nutrition_ai_extractor import (
    extract_nutrition_from_ocr
)


sample_ocr = """
NUTRITIONAL INFORMATION

Serving Size: 30 g (approx. 15 chips)
Servings Per Pack: About 2

Per 100g | Per Serving | %RDA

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

INGREDIENTS:

Potatoes, Edible Vegetable Oil (Palmolein Oil),
Iodised Salt, Antioxidant (INS 319).
"""


result = extract_nutrition_from_ocr(
    sample_ocr
)


print()
print("========== AI TABLE STRUCTURE ==========")
print()

print(result)

print()
print("========================================")