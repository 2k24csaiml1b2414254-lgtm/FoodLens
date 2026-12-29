import re

from models.nutrition_schema import (
    NutritionData,
    NutrientValues
)


def extract_numbers(value: str):
    """
    Extract all numeric values from a string.

    Example:
        "34.0 10.2" -> [34.0, 10.2]
    """

    matches = re.findall(
        r"\d+(?:\.\d+)?",
        value
    )

    return [
        float(number)
        for number in matches
    ]


def find_nutrient_values(
    text: str,
    patterns: list[str]
):
    """
    Try multiple regex patterns for a nutrient.

    OCR output is often inconsistent, so we
    support multiple possible formats.
    """

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:

            values = extract_numbers(
                match.group(1)
            )

            if values:
                return values

    return []


def first(values):

    if len(values) >= 1:
        return values[0]

    return None


def second(values):

    if len(values) >= 2:
        return values[1]

    return None


def parse_nutrition_text(
    text: str
) -> NutritionData:

    # Normalize OCR text
    text = text.replace("\r", "\n")

    # ==========================================
    # SERVING SIZE
    # ==========================================

    serving_match = re.search(
        r"Serving\s*Size\s*[:\-]?\s*"
        r"(\d+(?:\.\d+)?)\s*g",
        text,
        re.IGNORECASE
    )

    serving_size = (
        float(serving_match.group(1))
        if serving_match
        else None
    )

    # ==========================================
    # SERVINGS PER PACK
    # ==========================================

    servings_match = re.search(
        r"Servings?\s*Per\s*Pack"
        r".*?(\d+(?:\.\d+)?)",
        text,
        re.IGNORECASE
    )

    servings_per_pack = (
        float(servings_match.group(1))
        if servings_match
        else None
    )

    # ==========================================
    # NUTRIENTS
    # ==========================================

    energy_values = find_nutrient_values(
        text,
        [
            r"Energy.*?(\d+(?:\.\d+)?\s+\d+(?:\.\d+)?)",
            r"Energy.*?(\d+(?:\.\d+)?)"
        ]
    )

    protein_values = find_nutrient_values(
        text,
        [
            r"Protein\s*(?:\(g\))?.*?"
            r"(\d+(?:\.\d+)?\s+\d+(?:\.\d+)?)",

            r"Protein.*?(\d+(?:\.\d+)?)"
        ]
    )

    carbohydrate_values = find_nutrient_values(
        text,
        [
            r"Carbohydrate[s]?\s*(?:\(g\))?.*?"
            r"(\d+(?:\.\d+)?\s+\d+(?:\.\d+)?)",

            r"Carbohydrate[s]?.*?"
            r"(\d+(?:\.\d+)?)"
        ]
    )

    total_sugar_values = find_nutrient_values(
        text,
        [
            r"Total\s*Sugar[s]?\s*(?:\(g\))?.*?"
            r"(\d+(?:\.\d+)?\s+\d+(?:\.\d+)?)",

            r"Total\s*Sugar[s]?.*?"
            r"(\d+(?:\.\d+)?)"
        ]
    )

    added_sugar_values = find_nutrient_values(
        text,
        [
            r"Added\s*Sugar[s]?\s*(?:\(g\))?.*?"
            r"(\d+(?:\.\d+)?\s+\d+(?:\.\d+)?)",

            r"Added\s*Sugar[s]?.*?"
            r"(\d+(?:\.\d+)?)"
        ]
    )

    fat_values = find_nutrient_values(
        text,
        [
            r"Total\s*Fat\s*(?:\(g\))?.*?"
            r"(\d+(?:\.\d+)?\s+\d+(?:\.\d+)?)",

            r"Total\s*Fat.*?"
            r"(\d+(?:\.\d+)?)"
        ]
    )

    saturated_fat_values = find_nutrient_values(
        text,
        [
            r"Saturated\s*Fat\s*(?:\(g\))?.*?"
            r"(\d+(?:\.\d+)?\s+\d+(?:\.\d+)?)",

            r"Saturated\s*Fat.*?"
            r"(\d+(?:\.\d+)?)"
        ]
    )

    trans_fat_values = find_nutrient_values(
        text,
        [
            r"Trans\s*Fat\s*(?:\(g\))?.*?"
            r"(\d+(?:\.\d+)?\s+\d+(?:\.\d+)?)",

            r"Trans\s*Fat.*?"
            r"(\d+(?:\.\d+)?)"
        ]
    )

    fiber_values = find_nutrient_values(
        text,
        [
            r"Dietary\s*Fib(?:re|er)\s*(?:\(g\))?.*?"
            r"(\d+(?:\.\d+)?\s+\d+(?:\.\d+)?)",

            r"Dietary\s*Fib(?:re|er).*?"
            r"(\d+(?:\.\d+)?)"
        ]
    )

    sodium_values = find_nutrient_values(
        text,
        [
            r"Sodium\s*(?:\(mg\))?.*?"
            r"(\d+(?:\.\d+)?\s+\d+(?:\.\d+)?)",

            r"Sodium.*?"
            r"(\d+(?:\.\d+)?)"
        ]
    )

    # ==========================================
    # PER 100g
    # ==========================================

    per_100g = NutrientValues(

        energy_kcal=first(
            energy_values
        ),

        protein_g=first(
            protein_values
        ),

        carbohydrates_g=first(
            carbohydrate_values
        ),

        total_sugar_g=first(
            total_sugar_values
        ),

        added_sugar_g=first(
            added_sugar_values
        ),

        fat_g=first(
            fat_values
        ),

        saturated_fat_g=first(
            saturated_fat_values
        ),

        trans_fat_g=first(
            trans_fat_values
        ),

        fiber_g=first(
            fiber_values
        ),

        sodium_mg=first(
            sodium_values
        )
    )

    # ==========================================
    # PER SERVING
    # ==========================================

    per_serving = NutrientValues(

        energy_kcal=second(
            energy_values
        ),

        protein_g=second(
            protein_values
        ),

        carbohydrates_g=second(
            carbohydrate_values
        ),

        total_sugar_g=second(
            total_sugar_values
        ),

        added_sugar_g=second(
            added_sugar_values
        ),

        fat_g=second(
            fat_values
        ),

        saturated_fat_g=second(
            saturated_fat_values
        ),

        trans_fat_g=second(
            trans_fat_values
        ),

        fiber_g=second(
            fiber_values
        ),

        sodium_mg=second(
            sodium_values
        )
    )

    # ==========================================
    # FINAL RESULT
    # ==========================================

    return NutritionData(

        serving_size_g=serving_size,

        servings_per_pack=servings_per_pack,

        per_100g=per_100g,

        per_serving=per_serving
    )