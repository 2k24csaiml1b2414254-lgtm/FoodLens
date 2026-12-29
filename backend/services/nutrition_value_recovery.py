import math


def decimal_candidates(raw_value: str):
    """
    Generate possible interpretations of an OCR token.

    Examples:
        "65"  -> [65.0, 6.5]
        "530" -> [530.0, 53.0, 5.3]
        "05"  -> [5.0, 0.5]
        "01"  -> [1.0, 0.1]
        "00"  -> [0.0]
    """

    raw_value = raw_value.strip()

    if not raw_value:
        return []

    if "." in raw_value:

        try:
            return [float(raw_value)]

        except ValueError:
            return []

    if not raw_value.isdigit():
        return []

    candidates = []

    # Original value
    candidates.append(float(raw_value))

    # Decimal after each digit
    for position in range(1, len(raw_value)):

        candidate = (
            raw_value[:-position]
            + "."
            + raw_value[-position:]
        )

        value = float(candidate)

        if value not in candidates:
            candidates.append(value)

    return candidates


def calculate_error(expected, actual):

    if expected == 0:

        if actual == 0:
            return 0.0

        return math.inf

    return (
        abs(actual - expected)
        / abs(expected)
    ) * 100


def nutrient_plausibility(
    nutrient,
    value_100g,
    raw_100g
):
    """
    Give a plausibility score based on the nutrient.

    This is NOT declaring a medical limit.
    It is only helping resolve OCR decimal placement.
    """

    score = 0

    # -------------------------------
    # Macronutrients
    # -------------------------------

    if nutrient in {
        "protein_g",
        "carbohydrates_g",
        "fat_g",
        "fiber_g",
        "saturated_fat_g",
        "total_sugar_g",
        "added_sugar_g",
        "trans_fat_g"
    }:

        if 0 <= value_100g <= 100:
            score += 20

        if value_100g > 100:
            score -= 100


    # -------------------------------
    # Small-value nutrients
    # -------------------------------

    if nutrient in {
        "total_sugar_g",
        "added_sugar_g",
        "trans_fat_g"
    }:

        if 0 <= value_100g <= 10:
            score += 20


    # -------------------------------
    # Leading-zero OCR
    # -------------------------------

    if (
        len(raw_100g) == 2
        and raw_100g.startswith("0")
    ):

        if value_100g < 1:
            score += 40


    return score


def recover_value_using_serving_size(
    per_100g_raw: str,
    per_serving_raw: str,
    serving_size_g: float,
    unit: str = "g",
    nutrient: str | None = None
):
    """
    Recover nutrition values from raw OCR tokens.

    The result is based on:

    1. Candidate decimal interpretations
    2. Nutrient/unit plausibility
    3. Serving-size mathematical consistency

    Ambiguous values are marked for review.
    """

    if serving_size_g <= 0:

        return {
            "per_100g": None,
            "per_serving": None,
            "status": "invalid_serving_size",
            "confidence": 0.0,
            "needs_review": True
        }


    candidates_100g = decimal_candidates(
        per_100g_raw
    )

    candidates_serving = decimal_candidates(
        per_serving_raw
    )


    if not candidates_100g or not candidates_serving:

        return {
            "per_100g": None,
            "per_serving": None,
            "status": "invalid_ocr_value",
            "confidence": 0.0,
            "needs_review": True
        }


    candidates = []


    for value_100g in candidates_100g:

        expected_serving = (
            value_100g
            * serving_size_g
            / 100
        )


        for value_serving in candidates_serving:

            error = calculate_error(
                expected_serving,
                value_serving
            )


            if error > 10:
                continue


            score = 100 - error


            # --------------------------------
            # Nutrient plausibility
            # --------------------------------

            score += nutrient_plausibility(
                nutrient,
                value_100g,
                per_100g_raw
            )


            # --------------------------------
            # Unit constraints
            # --------------------------------

            if unit == "g":

                if 0 <= value_100g <= 100:
                    score += 10

                if value_100g > 100:
                    score -= 100


            elif unit == "mg":

                if 50 <= value_100g <= 5000:
                    score += 20


            candidates.append({

                "per_100g": value_100g,

                "per_serving": value_serving,

                "expected_per_serving": round(
                    expected_serving,
                    2
                ),

                "error_percent": round(
                    error,
                    2
                ),

                "score": round(
                    score,
                    2
                )
            })


    if not candidates:

        return {

            "per_100g": None,

            "per_serving": None,

            "status": "suspicious",

            "confidence": 0.1,

            "needs_review": True
        }


    candidates.sort(
        key=lambda item: item["score"],
        reverse=True
    )


    best = candidates[0]


    # --------------------------------
    # Check ambiguity
    # --------------------------------

    if len(candidates) > 1:

        second = candidates[1]

        score_difference = (
            best["score"]
            - second["score"]
        )

    else:

        score_difference = 999


    if (
        best["error_percent"] <= 5
        and score_difference >= 10
    ):

        status = "high_confidence"
        confidence = 0.95
        needs_review = False

    elif (
        best["error_percent"] <= 10
        and score_difference >= 5
    ):

        status = "medium_confidence"
        confidence = 0.75
        needs_review = False

    else:

        status = "ambiguous"
        confidence = 0.50
        needs_review = True


    return {

        "per_100g": best["per_100g"],

        "per_serving": best["per_serving"],

        "expected_per_serving": (
            best["expected_per_serving"]
        ),

        "error_percent": (
            best["error_percent"]
        ),

        "status": status,

        "confidence": confidence,

        "needs_review": needs_review
    }