from services.ingredient_normalizer import (
    normalize_ingredients
)


sample_ai_result = {
    "ingredients": [
        {
            "name": " Potatoes ",
            "additive_code": None,
            "confidence": 1.0
        },
        {
            "name": "Edible   Vegetable Oil (Palmolein Oil)",
            "additive_code": None,
            "confidence": 1.0
        },
        {
            "name": " Iodised Salt ",
            "additive_code": None,
            "confidence": 1.0
        },
        {
            "name": "Antioxidant",
            "additive_code": "ins-319",
            "confidence": 1.0
        }
    ],
    "overall_confidence": 1.0,
    "needs_review": False
}


result = normalize_ingredients(
    sample_ai_result
)

print(result)