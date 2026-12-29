from services.ingredient_explanation_service import (
    build_ingredient_explanations
)


sample_ingredients = [
    {
        "name": "Potatoes",
        "additive_code": None,
        "confidence": 1.0,
        "reference": None
    },
    {
        "name": "Edible Vegetable Oil (Palmolein Oil)",
        "additive_code": None,
        "confidence": 1.0,
        "reference": None
    },
    {
        "name": "Iodised Salt",
        "additive_code": None,
        "confidence": 1.0,
        "reference": None
    },
    {
        "name": "Antioxidant",
        "additive_code": "INS 319",
        "confidence": 1.0,
        "reference": {
            "additive_code": "INS 319",
            "official_name": "Tertiary butylhydroquinone",
            "synonym": "TBHQ",
            "functional_class": "Antioxidant",
            "description": (
                "An antioxidant food additive used "
                "to help protect foods from oxidation."
            ),
            "authority": (
                "FAO/WHO JECFA and Codex GSFA"
            ),
            "source_year": 2025,
            "source_url": (
                "https://www.fao.org/gsfaonline/"
                "additives/details.html?id=190"
            )
        }
    }
]


result = build_ingredient_explanations(
    sample_ingredients
)

for item in result:
    print(item)