import re


def normalize_ocr_text(text: str) -> str:
    """
    Normalize common OCR artifacts while preserving
    the structure of nutrition-table rows.
    """

    # Normalize line endings
    text = text.replace("\r", "\n")

    # Replace common OCR punctuation artifacts
    text = text.replace("|", " | ")
    text = text.replace("[", " ")
    text = text.replace("]", " ")
    text = text.replace("{", " ")
    text = text.replace("}", " ")

    # Normalize multiple spaces
    text = re.sub(
        r"[ \t]+",
        " ",
        text
    )

    # Normalize repeated pipes
    text = re.sub(
        r"\s*\|\s*",
        " | ",
        text
    )

    # Common OCR nutrient-name corrections
    replacements = {
        "Carbohyérate": "Carbohydrate",
        "Carbohyérate": "Carbohydrate",
        "Total Sugas": "Total Sugars",
        "Total sugars": "Total Sugars",
        "Added Sugars": "Added Sugars",
        "Dietary Fibre": "Dietary Fibre",
        "Godium": "Sodium",
        "Sauter": "Saturated",
    }

    for old, new in replacements.items():
        text = text.replace(
            old,
            new
        )

    # Remove obviously irrelevant table decoration
    text = re.sub(
        r"[^\S\n]+",
        " ",
        text
    )

    return text.strip()