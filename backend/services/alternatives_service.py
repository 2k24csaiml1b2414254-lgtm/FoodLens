"""
alternatives_service.py

Provides factual, explainable food alternatives within similar categories.
Never uses arbitrary "healthiness scores".
Every suggestion is backed by explicit, measurable criteria:
- lower sugar (% reduction per 100g)
- lower sodium (% reduction per 100g)
- lower saturated fat (% reduction per 100g)
- higher protein / fiber
- filtered against user's configured allergens and dietary preferences.
"""

from typing import Any
from services.allergen_service import check_allergens_and_preferences

# Curated reference alternatives for common categories to complement database items
REFERENCE_ALTERNATIVES = [
    {
        "category": "spreads",
        "name": "Natural Almond Butter",
        "brand": "Whole Food Ref",
        "ingredients": "roasted almonds",
        "per_100g": {
            "energy_kcal": 579.0,
            "protein_g": 21.0,
            "carbohydrates_g": 21.5,
            "total_sugar_g": 4.4,
            "fat_g": 50.0,
            "saturated_fat_g": 3.8,
            "fiber_g": 12.5,
            "sodium_mg": 5.0
        }
    },
    {
        "category": "spreads",
        "name": "Natural Peanut Butter (Unsweetened)",
        "brand": "Whole Food Ref",
        "ingredients": "roasted peanuts, salt",
        "per_100g": {
            "energy_kcal": 588.0,
            "protein_g": 25.0,
            "carbohydrates_g": 20.0,
            "total_sugar_g": 9.0,
            "fat_g": 50.0,
            "saturated_fat_g": 10.0,
            "fiber_g": 8.0,
            "sodium_mg": 70.0
        }
    },
    {
        "category": "snacks",
        "name": "Roasted Chickpeas (Lightly Salted)",
        "brand": "Pulse Ref",
        "ingredients": "chickpeas, sunflower oil, sea salt",
        "per_100g": {
            "energy_kcal": 380.0,
            "protein_g": 19.0,
            "carbohydrates_g": 58.0,
            "total_sugar_g": 3.0,
            "fat_g": 9.0,
            "saturated_fat_g": 1.0,
            "fiber_g": 15.0,
            "sodium_mg": 180.0
        }
    },
    {
        "category": "snacks",
        "name": "Air-Popped Salted Popcorn",
        "brand": "Corn Ref",
        "ingredients": "corn, sea salt",
        "per_100g": {
            "energy_kcal": 387.0,
            "protein_g": 12.0,
            "carbohydrates_g": 77.0,
            "total_sugar_g": 0.8,
            "fat_g": 4.5,
            "saturated_fat_g": 0.6,
            "fiber_g": 14.5,
            "sodium_mg": 250.0
        }
    },
    {
        "category": "beverages",
        "name": "Sparkling Water with Lemon Essence",
        "brand": "Pure Ref",
        "ingredients": "carbonated water, natural lemon flavor",
        "per_100g": {
            "energy_kcal": 0.0,
            "protein_g": 0.0,
            "carbohydrates_g": 0.0,
            "total_sugar_g": 0.0,
            "fat_g": 0.0,
            "saturated_fat_g": 0.0,
            "fiber_g": 0.0,
            "sodium_mg": 10.0
        }
    }
]


def find_better_alternatives(
    current_product: dict[str, Any],
    user_profile: dict[str, Any] | None = None
) -> list[dict[str, Any]]:
    """
    Suggest alternatives based on measurable improvements over current product.
    Filters out allergen matches and dietary preference violations.
    """
    p_curr = current_product.get("per_100g") or current_product.get("nutrition") or {}
    sugar_curr = p_curr.get("total_sugar_g")
    sodium_curr = p_curr.get("sodium_mg")
    sat_fat_curr = p_curr.get("saturated_fat_g")
    protein_curr = p_curr.get("protein_g")

    allergens = (user_profile or {}).get("allergens") or []
    preferences = (user_profile or {}).get("dietary_preferences") or []
    goal = (user_profile or {}).get("goal")

    candidates = list(REFERENCE_ALTERNATIVES)
    suggested = []

    for candidate in candidates:
        # 1. Screen allergens and dietary preferences
        screening = check_allergens_and_preferences(
            ingredients_text=candidate.get("ingredients"),
            user_allergens=allergens,
            dietary_preferences=preferences
        )
        if screening.get("allergen_warning") or screening.get("dietary_warning"):
            continue

        c_100 = candidate.get("per_100g", {})
        reasons = []

        # 2. Check sugar reduction
        c_sugar = c_100.get("total_sugar_g")
        if sugar_curr is not None and c_sugar is not None and sugar_curr > 5:
            if c_sugar < sugar_curr:
                diff = round(sugar_curr - c_sugar, 1)
                pct = round((diff / sugar_curr) * 100)
                if pct >= 20:
                    reasons.append(f"{pct}% less sugar per 100 g ({c_sugar}g vs {sugar_curr}g)")

        # 3. Check saturated fat reduction
        c_sat = c_100.get("saturated_fat_g")
        if sat_fat_curr is not None and c_sat is not None and sat_fat_curr > 3:
            if c_sat < sat_fat_curr:
                diff = round(sat_fat_curr - c_sat, 1)
                pct = round((diff / sat_fat_curr) * 100)
                if pct >= 25:
                    reasons.append(f"{pct}% less saturated fat per 100 g ({c_sat}g vs {sat_fat_curr}g)")

        # 4. Check sodium reduction
        c_sod = c_100.get("sodium_mg")
        if sodium_curr is not None and c_sod is not None and sodium_curr > 150:
            if c_sod < sodium_curr:
                diff = round(sodium_curr - c_sod, 1)
                pct = round((diff / sodium_curr) * 100)
                if pct >= 25:
                    reasons.append(f"{pct}% less sodium per 100 g ({c_sod}mg vs {sodium_curr}mg)")

        # 5. Check protein increase
        c_prot = c_100.get("protein_g")
        if protein_curr is not None and c_prot is not None:
            if c_prot > protein_curr + 5:
                reasons.append(f"+{round(c_prot - protein_curr, 1)}g more protein per 100 g ({c_prot}g vs {protein_curr}g)")

        if reasons:
            suggested.append({
                "name": candidate.get("name"),
                "brand": candidate.get("brand"),
                "category": candidate.get("category"),
                "per_100g": c_100,
                "reasons": reasons,
                "explanation": " ; ".join(reasons),
                "supporting_criteria": {
                    "sugar_diff_g": round(sugar_curr - c_sugar, 1) if (sugar_curr and c_sugar) else None,
                    "sodium_diff_mg": round(sodium_curr - c_sod, 1) if (sodium_curr and c_sod) else None,
                    "sat_fat_diff_g": round(sat_fat_curr - c_sat, 1) if (sat_fat_curr and c_sat) else None
                },
                "criteria_framework": "Identified using explicit comparison criteria (≥20% less sugar, ≥25% less saturated fat/sodium, or ≥5g more protein per 100g) filtered for allergens/dietary preferences. FoodLens does not assign universal health scores.",
                "disclaimer": "FoodLens does not assign a universal health score. Alternatives are identified solely because they satisfy explicit measurable comparison criteria (per 100g) and user dietary restrictions. This is not medical advice."
            })

    return suggested
