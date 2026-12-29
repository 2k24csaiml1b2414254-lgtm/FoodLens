from typing import Any

from sqlalchemy.orm import Session
from services.ingredient_explanation_service import (
    build_ingredient_explanations
)
from services.ingredient_ai_extractor import (
    extract_ingredients_from_image
)

from services.ingredient_normalizer import (
    normalize_ingredients
)

from services.ingredient_reference_service import (
    get_additive_references
)


def analyze_ingredients(
    db: Session,
    image_path: str
) -> dict[str, Any]:
    """
    Complete Ingredient Intelligence pipeline.

    Flow:
    Image
      ↓
    AI extraction
      ↓
    Normalization
      ↓
    Additive reference lookup
    """

    # --------------------------------------------------
    # 1. Extract ingredients from image
    # --------------------------------------------------

    ai_result = extract_ingredients_from_image(
        image_path
    )

    # --------------------------------------------------
    # 2. Normalize extracted ingredients
    # --------------------------------------------------

    normalized_result = normalize_ingredients(
        ai_result
    )

    ingredients = normalized_result.get(
        "ingredients",
        []
    )

    # --------------------------------------------------
    # 3. Collect additive codes
    # --------------------------------------------------

    additive_codes = []

    for ingredient in ingredients:

        additive_code = ingredient.get(
            "additive_code"
        )

        if (
            additive_code
            and additive_code not in additive_codes
        ):
            additive_codes.append(
                additive_code
            )

    # --------------------------------------------------
    # 4. Look up verified references
    # --------------------------------------------------

    references = get_additive_references(
        db=db,
        additive_codes=additive_codes
    )

    # --------------------------------------------------
    # 5. Attach references to ingredients
    # --------------------------------------------------

    enriched_ingredients = []

    for ingredient in ingredients:

        additive_code = ingredient.get(
            "additive_code"
        )

        reference = None

        if additive_code:
            reference = references.get(
                additive_code
            )

        enriched_ingredients.append({
            "name": ingredient.get("name"),
            "additive_code": additive_code,
            "confidence": ingredient.get(
                "confidence"
            ),
            "reference": reference
        })

    explanations = build_ingredient_explanations(
    enriched_ingredients
)

    return {
        "ingredients": enriched_ingredients,
        "explanations": explanations,
        "overall_confidence": normalized_result.get(
            "overall_confidence",
            0.0
        ),
        "needs_review": normalized_result.get(
            "needs_review",
            False
        ),
        "additives_found": len(
            additive_codes
        )
    }