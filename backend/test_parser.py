from services.nutrition_parser import parse_nutrition_text


sample_text = """
NUTRITIONAL INFORMATION

Serving Size: 30 g
Servings Per Pack: About 2

Energy 536 161 kcal
Protein 6.5 2.0 g
Carbohydrate 53.0 15.9 g
Total Sugars 0.5 0.2 g
Added Sugars 0.0 0.0 g
Total Fat 34.0 10.2 g
Saturated Fat 14.0 4.2 g
Trans Fat 0.1 0.0 g
Dietary Fibre 4.0 1.2 g
Sodium 680 204 mg
"""


result = parse_nutrition_text(
    sample_text
)


print(
    result.model_dump_json(
        indent=2
    )
)