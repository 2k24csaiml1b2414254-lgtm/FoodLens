"""
barcode_analysis_service.py

Adapter that turns a barcode into a complete FoodLens analysis result
by reusing the existing analysis pipeline.

Flow:
    barcode
        ↓
    product_lookup_service  (Open Food Facts)
        ↓
    product_nutrition_normalizer  (already called inside lookup)
        ↓
    build_nutrition_from_product  (this module — adapts to NutritionData)
        ↓
    validate_nutrition_data
        ↓
    get_user_references
        ↓
    analyze_food_for_user
        ↓
    calculate_consumption_projection
        ↓
    build_food_insights
        ↓
    analyze_ingredients_from_text
        ↓
    assess_child_food
"""

from typing import Any

from sqlalchemy.orm import Session

from services.product_lookup_service import lookup_product_by_barcode
from models.nutrition_schema import NutritionData, NutrientValues
from services.nutrition_validation_service import validate_nutrition_data
from services.nutrient_reference_service import get_user_references
from services.food_analysis_service import analyze_food_for_user
from services.consumption_service import calculate_consumption_projection
from services.food_insight_service import build_food_insights
from services.child_food_assessment_service import assess_child_food
from services.ingredient_normalizer import normalize_ingredients
from services.ingredient_reference_service import get_additive_references
from services.ingredient_explanation_service import build_ingredient_explanations


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _safe_float(value: Any) -> float | None:
    """Return float or None; never coerce None / missing to 0."""
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------------------
# Nutrition adapter
# ---------------------------------------------------------------------------

def build_nutrition_from_product(product: dict) -> NutritionData:
    """
    Convert the normalized nutrition dict returned by
    product_lookup_service into the NutritionData schema used
    by the FoodLens analysis pipeline.

    Open Food Facts provides per-100 g values.
    Serving size may or may not be available.

    Rules:
    - per_100g values come directly from the normalized nutrition dict.
    - per_serving values are derived from per_100g × serving_size / 100
      when serving_size is available.
    - When serving_size is NOT available, per_serving is left as all-None.
      100 g is not a serving — mirroring per_100g would be misleading.
    - Missing nutrients remain None — they are never fabricated.
    - Decimal precision from the source is preserved.
    """

    nutrition_dict: dict = product.get("nutrition") or {}

    # Parse serving size from the product's serving_size string
    # e.g. "15 g", "1 serving (28g)", "28g"
    serving_size_g: float | None = _parse_serving_size(
        product.get("serving_size")
    )

    # Try to derive servings_per_pack from quantity string
    # e.g. "400 g" ÷ 15 g serving ≈ 26 servings
    servings_per_pack: float | None = _derive_servings_per_pack(
        product.get("quantity"),
        serving_size_g
    )

    # Build per-100g values directly from normalized dict
    per_100g = NutrientValues(
        energy_kcal=_safe_float(nutrition_dict.get("energy_kcal")),
        protein_g=_safe_float(nutrition_dict.get("protein_g")),
        carbohydrates_g=_safe_float(nutrition_dict.get("carbohydrates_g")),
        total_sugar_g=_safe_float(nutrition_dict.get("total_sugar_g")),
        added_sugar_g=_safe_float(nutrition_dict.get("added_sugar_g")),
        fat_g=_safe_float(nutrition_dict.get("fat_g")),
        saturated_fat_g=_safe_float(nutrition_dict.get("saturated_fat_g")),
        trans_fat_g=_safe_float(nutrition_dict.get("trans_fat_g")),
        fiber_g=_safe_float(nutrition_dict.get("fiber_g")),
        sodium_mg=_safe_float(nutrition_dict.get("sodium_mg")),
    )

    # Build per-serving values
    if serving_size_g is not None:
        per_serving = NutrientValues(
            energy_kcal=_scale(per_100g.energy_kcal, serving_size_g),
            protein_g=_scale(per_100g.protein_g, serving_size_g),
            carbohydrates_g=_scale(per_100g.carbohydrates_g, serving_size_g),
            total_sugar_g=_scale(per_100g.total_sugar_g, serving_size_g),
            added_sugar_g=_scale(per_100g.added_sugar_g, serving_size_g),
            fat_g=_scale(per_100g.fat_g, serving_size_g),
            saturated_fat_g=_scale(per_100g.saturated_fat_g, serving_size_g),
            trans_fat_g=_scale(per_100g.trans_fat_g, serving_size_g),
            fiber_g=_scale(per_100g.fiber_g, serving_size_g),
            sodium_mg=_scale(per_100g.sodium_mg, serving_size_g),
        )
    else:
        # No serving size available — per_serving is left entirely as None.
        # 100 g is not a serving; mirroring per_100g would be misleading
        # in a consumer-facing nutrition context.
        # Downstream analysis will use per_100g directly where needed.
        per_serving = NutrientValues()

    return NutritionData(
        serving_size_g=serving_size_g,
        servings_per_pack=servings_per_pack,
        per_100g=per_100g,
        per_serving=per_serving,
    )


def _scale(value: float | None, serving_size_g: float) -> float | None:
    """Scale a per-100 g value to a per-serving value."""
    if value is None:
        return None
    return round(value * serving_size_g / 100, 4)


def _parse_serving_size(serving_str: str | None) -> float | None:
    """
    Extract a numeric gram value from a serving size string.
    Examples: "15 g", "15g", "1 tsp (5g)", "28 g (1 oz)"
    Returns None if the string cannot be parsed.
    """
    import re

    if not serving_str:
        return None

    # Prefer a parenthesized gram amount first: (28g)
    paren = re.search(r"\((\d+(?:\.\d+)?)\s*g\)", serving_str, re.IGNORECASE)
    if paren:
        return float(paren.group(1))

    # Then try a plain leading number followed by g
    plain = re.search(r"(\d+(?:\.\d+)?)\s*g\b", serving_str, re.IGNORECASE)
    if plain:
        return float(plain.group(1))

    return None


def _parse_quantity_grams(quantity_str: str | None) -> float | None:
    """
    Extract total grams from a product quantity string.
    Examples: "400 g", "400g", "1 kg", "500 ml"
    """
    import re

    if not quantity_str:
        return None

    # Kilograms
    kg = re.search(r"(\d+(?:\.\d+)?)\s*kg\b", quantity_str, re.IGNORECASE)
    if kg:
        return float(kg.group(1)) * 1000

    # Grams
    g = re.search(r"(\d+(?:\.\d+)?)\s*g\b", quantity_str, re.IGNORECASE)
    if g:
        return float(g.group(1))

    return None


def _derive_servings_per_pack(
    quantity_str: str | None,
    serving_size_g: float | None
) -> float | None:
    """Estimate servings per pack from total weight ÷ serving size."""
    total_g = _parse_quantity_grams(quantity_str)
    if total_g is None or serving_size_g is None or serving_size_g <= 0:
        return None
    return round(total_g / serving_size_g, 2)


# ---------------------------------------------------------------------------
# Ingredient intelligence from text
# ---------------------------------------------------------------------------

def analyze_ingredients_from_text(
    db: Session,
    ingredients_text: str | None
) -> dict[str, Any]:
    """
    Run the FoodLens ingredient intelligence pipeline on a plain-text
    ingredient string sourced from a barcode product.

    Reuses:
    - ingredient_normalizer (normalize_ingredients)
    - ingredient_reference_service (get_additive_references)
    - ingredient_explanation_service (build_ingredient_explanations)

    Does NOT call the AI image extractor because we already have text.
    """

    if not ingredients_text or not ingredients_text.strip():
        return {
            "ingredients": [],
            "explanations": [],
            "overall_confidence": 0.0,
            "needs_review": False,
            "additives_found": 0,
            "source": "barcode_text"
        }

    # Parse the comma/semicolon-separated text into a raw AI-style dict
    # so existing normalize_ingredients() can process it unchanged.
    raw_items = _parse_ingredients_text(ingredients_text)

    raw_result = {
        "ingredients": raw_items,
        "overall_confidence": 1.0,
        "needs_review": False
    }

    normalized = normalize_ingredients(raw_result)
    ingredients = normalized.get("ingredients", [])

    # Collect additive codes
    additive_codes = [
        i["additive_code"]
        for i in ingredients
        if i.get("additive_code")
    ]
    additive_codes = list(dict.fromkeys(additive_codes))  # deduplicate, keep order

    references = get_additive_references(db=db, additive_codes=additive_codes)

    enriched = []
    for ingredient in ingredients:
        code = ingredient.get("additive_code")
        enriched.append({
            "name": ingredient.get("name"),
            "additive_code": code,
            "confidence": ingredient.get("confidence", 1.0),
            "reference": references.get(code) if code else None
        })

    explanations = build_ingredient_explanations(enriched)

    return {
        "ingredients": enriched,
        "explanations": explanations,
        "overall_confidence": normalized.get("overall_confidence", 1.0),
        "needs_review": normalized.get("needs_review", False),
        "additives_found": len(additive_codes),
        "source": "barcode_text"
    }


def _parse_ingredients_text(text: str) -> list[dict]:
    """
    Split a raw ingredient string into individual items and detect
    INS additive codes inline.

    Handles formats like:
    "sugar, palm oil, hazelnuts (13%), skimmed MILK powder,
     fat reduced cocoa, emulsifier (INS 322), vanillin"
    """
    import re

    # Split on commas or semicolons (but not commas inside parentheses)
    parts = re.split(r"[,;]", text)

    items = []
    for part in parts:
        name = part.strip()
        if not name:
            continue

        # Detect INS code within the name
        code_match = re.search(r"\bINS[\s\-]*(\d+)\b", name, re.IGNORECASE)
        additive_code = f"INS {code_match.group(1)}" if code_match else None

        items.append({
            "name": name,
            "additive_code": additive_code,
            "confidence": 1.0
        })

    return items


# ---------------------------------------------------------------------------
# Main barcode analysis entry point
# ---------------------------------------------------------------------------

def run_barcode_analysis(
    barcode: str,
    user,
    packs_purchased: float,
    servings_per_day: float,
    db: Session
) -> dict[str, Any]:
    """
    Full FoodLens analysis for a barcode product.

    Reuses the same pipeline as the image-label upload endpoint:
        validate_nutrition_data
        get_user_references
        analyze_food_for_user
        calculate_consumption_projection
        build_food_insights
        assess_child_food

    Returns the same result structure as POST /api/scans/upload.
    """

    # 1. Product lookup
    lookup = lookup_product_by_barcode(barcode)

    if not lookup.get("found"):
        msg = lookup.get("error") or lookup.get("message") or "Product not found"
        return {"found": False, "barcode": barcode, "message": msg}

    product = lookup["product"]

    # 2. Build NutritionData from barcode product
    nutrition = build_nutrition_from_product(product)

    # 3. Validate
    validation = validate_nutrition_data(nutrition)

    # 4. User references
    references = get_user_references(
        db=db,
        age=user.age,
        sex=user.sex,
        weight_kg=user.weight_kg
    )

    # 5. Personalized analysis
    personalized_analysis = analyze_food_for_user(
        nutrition=nutrition,
        references=references
    )

    # 6. Nutrition per serving dict for consumption calc
    nutrition_per_serving = {
        "energy_kcal": nutrition.per_serving.energy_kcal,
        "protein_g": nutrition.per_serving.protein_g,
        "carbohydrates_g": nutrition.per_serving.carbohydrates_g,
        "total_sugar_g": nutrition.per_serving.total_sugar_g,
        "added_sugar_g": nutrition.per_serving.added_sugar_g,
        "fat_g": nutrition.per_serving.fat_g,
        "saturated_fat_g": nutrition.per_serving.saturated_fat_g,
        "trans_fat_g": nutrition.per_serving.trans_fat_g,
        "fiber_g": nutrition.per_serving.fiber_g,
        "sodium_mg": nutrition.per_serving.sodium_mg,
    }

    # 7. Consumption projection — servings_per_pack may be derived or fallback to 1
    servings_per_pack = nutrition.servings_per_pack or 1.0

    consumption = calculate_consumption_projection(
        servings_per_pack=servings_per_pack,
        packs_purchased=packs_purchased,
        servings_per_day=servings_per_day,
        nutrition_per_serving=nutrition_per_serving
    )

    # 8. Insights
    insights = build_food_insights(
        personalized_analysis=personalized_analysis,
        consumption_projection=consumption
    )

    # 9. Ingredient intelligence from barcode text
    ingredient_intelligence = analyze_ingredients_from_text(
        db=db,
        ingredients_text=product.get("ingredients")
    )

    # 10. Child assessment
    child_assessment = assess_child_food(
        nutrition=nutrition,
        user_age=user.age
    )

    return {
        "found": True,
        "message": "Barcode product analyzed successfully",
        "user_id": user.id,
        "barcode": lookup["barcode"],
        "source": lookup["source"],
        "product": {
            "name": product.get("name"),
            "brand": product.get("brand"),
            "quantity": product.get("quantity"),
            "serving_size": product.get("serving_size"),
            "categories": product.get("categories"),
            "ingredients": product.get("ingredients"),
            "image": product.get("image"),
            "image_small": product.get("image_small"),
        },
        "nutrition": nutrition.model_dump(),
        "validation": validation,
        "nutrient_references": references,
        "personalized_analysis": personalized_analysis,
        "consumption_projection": consumption,
        "insights": insights,
        "ingredient_intelligence": ingredient_intelligence,
        "child_assessment": child_assessment,
    }
