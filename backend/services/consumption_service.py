def calculate_consumption_projection(
    servings_per_pack: float,
    packs_purchased: float,
    servings_per_day: float,
    nutrition_per_serving: dict
):
    """
    Calculate estimated duration and nutrient exposure
    based on purchased quantity and consumption frequency.
    """

    if servings_per_pack <= 0:
        raise ValueError(
            "Servings per pack must be greater than 0."
        )

    if packs_purchased <= 0:
        raise ValueError(
            "Packs purchased must be greater than 0."
        )

    if servings_per_day <= 0:
        raise ValueError(
            "Servings per day must be greater than 0."
        )

    total_servings = (
        servings_per_pack * packs_purchased
    )

    estimated_days = (
        total_servings / servings_per_day
    )

    daily_nutrients = {}

    total_nutrients = {}

    for nutrient, amount in nutrition_per_serving.items():

        if amount is None:
            continue

        daily_nutrients[nutrient] = round(
            amount * servings_per_day,
            2
        )

        total_nutrients[nutrient] = round(
            amount * total_servings,
            2
        )

    return {
        "packs_purchased": packs_purchased,
        "servings_per_pack": servings_per_pack,
        "servings_per_day": servings_per_day,
        "total_servings": round(
            total_servings,
            2
        ),
        "estimated_days": round(
            estimated_days,
            2
        ),
        "daily_nutrients": daily_nutrients,
        "total_nutrients": total_nutrients
    }