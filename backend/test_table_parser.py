from services.nutrition_table_parser import (
    parse_nutrition_rows
)


sample_text = """
NUTRITIONAL INFORMATION

Serving Size: 30 g
Servings Per Pack: About 2

Per 100g | Per Serving | %RDA

Protein() | 65 | 20 | a%
Carbohydrate(@) | 530 | 159 | 6%
Total Sugars(ay) | 05 | 02 | -
Added Sugars() | 00 | 00 | -
Total Fat(g) | 340 | 102 | -
Saturated Fat(g) | 140 | 42 | -
Trans Fat(g) | 01 | 00 | 0%
Dietary Fibre(g) | 40 | 12 | 5%
Sodium (mg) | 680 | 204 | 10%
"""


result = parse_nutrition_rows(
    sample_text
)


print(
    "\n========== TABLE PARSER ==========\n"
)

for nutrient, data in result.items():

    print(
        f"{nutrient}: {data}"
    )

print(
    "\n===================================\n"
)