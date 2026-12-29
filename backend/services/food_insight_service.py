from typing import Any


NUTRIENT_LABELS = {
    "energy_kcal": ("Energy", "kcal"),
    "protein_g": ("Protein", "g"),
    "carbohydrates_g": ("Carbohydrates", "g"),
    "total_sugar_g": ("Total sugar", "g"),
    "added_sugar_g": ("Added sugar", "g"),
    "fat_g": ("Fat", "g"),
    "saturated_fat_g": ("Saturated fat", "g"),
    "trans_fat_g": ("Trans fat", "g"),
    "fiber_g": ("Fibre", "g"),
    "sodium_mg": ("Sodium", "mg"),
}


def get_nutrient_label_and_unit(
    nutrient: str
):
    """
    Return a user-friendly nutrient name and unit.
    """

    return NUTRIENT_LABELS.get(
        nutrient,
        (
            nutrient.replace("_", " ").title(),
            ""
        )
    )


def build_food_insights(
    personalized_analysis: dict[str, Any],
    consumption_projection: dict[str, Any]
) -> dict[str, Any]:
    """
    Build human-readable, data-backed insights.

    This service does not determine whether a food is
    universally healthy or unhealthy.
    """

    insights = []

    # ==========================================
    # 1. DAILY REFERENCE CONTRIBUTION
    # ==========================================

    for nutrient, data in personalized_analysis.items():

        amount = data.get("food_amount")
        food_unit = data.get("food_unit")
        percentage = data.get("percentage")

        if amount is None or percentage is None:
            continue

        label, unit = get_nutrient_label_and_unit(
            nutrient
        )

        insights.append({
            "type": "daily_reference_contribution",
            "nutrient": nutrient,
            "message": (
                f"One serving provides "
                f"{amount} {food_unit or unit} of {label}, "
                f"which is {percentage}% of the "
                f"configured daily reference."
            )
        })

    # ==========================================
    # 2. CONSUMPTION DURATION
    # ==========================================

    packs = consumption_projection.get(
        "packs_purchased"
    )

    servings_per_pack = consumption_projection.get(
        "servings_per_pack"
    )

    servings_per_day = consumption_projection.get(
        "servings_per_day"
    )

    total_servings = consumption_projection.get(
        "total_servings"
    )

    estimated_days = consumption_projection.get(
        "estimated_days"
    )

    if (
        packs is not None
        and servings_per_pack is not None
        and servings_per_day is not None
        and estimated_days is not None
    ):

        insights.append({
            "type": "consumption_duration",
            "message": (
                f"At {servings_per_day} serving(s) "
                f"per day, {packs} pack(s) containing "
                f"{servings_per_pack} serving(s) each "
                f"provide approximately "
                f"{total_servings} serving(s), "
                f"lasting about "
                f"{estimated_days} day(s)."
            )
        })

    # ==========================================
    # 3. DAILY EXPOSURE
    # ==========================================

    daily_nutrients = consumption_projection.get(
        "daily_nutrients",
        {}
    )

    for nutrient, amount in daily_nutrients.items():

        if amount is None:
            continue

        label, unit = get_nutrient_label_and_unit(
            nutrient
        )

        insights.append({
            "type": "daily_exposure",
            "nutrient": nutrient,
            "amount": amount,
            "unit": unit,
            "message": (
                f"At the selected consumption rate, "
                f"this product contributes approximately "
                f"{amount} {unit} of {label} per day."
            )
        })

    # ==========================================
    # 4. TOTAL PURCHASED EXPOSURE
    # ==========================================

    total_nutrients = consumption_projection.get(
        "total_nutrients",
        {}
    )

    total_exposure = {}

    for nutrient, amount in total_nutrients.items():

        if amount is None:
            continue

        label, unit = get_nutrient_label_and_unit(
            nutrient
        )

        total_exposure[nutrient] = {
            "label": label,
            "amount": amount,
            "unit": unit
        }

    return {
        "insights": insights,
        "total_exposure": total_exposure
    }