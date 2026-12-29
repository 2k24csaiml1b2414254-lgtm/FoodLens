import re


NUTRIENT_ALIASES = {
    "energy": "energy_kcal",

    "protein": "protein_g",

    "carbohydrate": "carbohydrates_g",
    "carbohydrates": "carbohydrates_g",

    "total sugars": "total_sugar_g",
    "total sugar": "total_sugar_g",

    "added sugars": "added_sugar_g",
    "added sugar": "added_sugar_g",

    "total fat": "fat_g",
    "fat": "fat_g",

    "saturated fat": "saturated_fat_g",

    "trans fat": "trans_fat_g",

    "dietary fibre": "fiber_g",
    "dietary fiber": "fiber_g",
    "fiber": "fiber_g",

    "sodium": "sodium_mg",
}


def normalize_label(label: str) -> str:

    label = label.lower()

    # Remove units
    label = re.sub(
        r"\(.*?\)",
        "",
        label
    )

    # Remove OCR symbols
    label = re.sub(
        r"[^a-z\s]",
        " ",
        label
    )

    # Normalize whitespace
    label = re.sub(
        r"\s+",
        " ",
        label
    )

    return label.strip()


def identify_nutrient(label: str):

    cleaned = normalize_label(
        label
    )

    # Exact match
    if cleaned in NUTRIENT_ALIASES:

        return NUTRIENT_ALIASES[
            cleaned
        ]

    # Partial match
    for name, field in NUTRIENT_ALIASES.items():

        if name in cleaned:

            return field

    return None


def extract_table_numbers(row: str):
    parts = re.split(r"\|", row)

    if len(parts) < 2:
        return []

    value_parts = parts[1:]

    numbers = []

    for part in value_parts:

        if "%" in part:
            continue

        matches = re.findall(
            r"\d+(?:\.\d+)?",
            part
        )

        for match in matches:

            numbers.append({
                "raw": match,
                "value": float(match)
            })

    return numbers[:2]

def parse_nutrition_rows(text: str):

    results = {}

    lines = text.splitlines()

    for line in lines:

        line = line.strip()

        if not line:
            continue

        nutrient = identify_nutrient(line)

        if nutrient is None:
            continue

        values = extract_table_numbers(line)

        if len(values) < 2:
            continue

        results[nutrient] = {
            "raw_values": values,
            "raw_text": line
        }

    return results