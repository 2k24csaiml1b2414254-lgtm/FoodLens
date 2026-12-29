from services.nutrition_table_parser import (
    parse_nutrition_rows
)

from services.nutrition_value_recovery import (
    recover_value_using_serving_size
)


sample_text = """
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


rows = parse_nutrition_rows(sample_text)


print()
print("========== RECOVERY FROM RAW OCR ==========")
print()


for nutrient, data in rows.items():

    values = data["raw_values"]

    if len(values) < 2:
        continue

    per_100g_raw = values[0]["raw"]
    per_serving_raw = values[1]["raw"]

    unit = (
        "mg"
        if nutrient == "sodium_mg"
        else "g"
    )

    result = recover_value_using_serving_size(

        per_100g_raw=per_100g_raw,

        per_serving_raw=per_serving_raw,

        serving_size_g=30,

        unit=unit
    )

    print(
        f"{nutrient}:"
    )

    print(
        f"  raw: "
        f"{per_100g_raw} / "
        f"{per_serving_raw}"
    )

    print(
        f"  recovered: "
        f"{result}"
    )

    print()