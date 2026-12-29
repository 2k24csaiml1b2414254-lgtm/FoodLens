from typing import Any


# WHO South-East Asia nutrient-profile thresholds
# used as a child-focused screening framework.
#
# Source: WHO Nutrient Profile Model for the South-East Asia Region (2017)
# Designed for assessing food marketing to children.
# Reference: https://www.who.int/publications/i/item/9789290225737
#
# IMPORTANT: These thresholds are used as a public-health screening framework.
# They are NOT medical safety limits and should never be presented as such.

CHILD_THRESHOLDS_PER_100G = {
    "saturated_fat_g": {
        "threshold": 3.5,
        "unit": "g",
        "label": "Saturated fat",
        "reason": (
            "This product is high in saturated fat under "
            "the child-focused nutrient profile."
        )
    },
    "total_sugar_g": {
        "threshold": 9.0,
        "unit": "g",
        "label": "Total sugar",
        "reason": (
            "This product is high in total sugars under "
            "the child-focused nutrient profile."
        )
    },
    "sodium_mg": {
        "threshold": 350.0,
        "unit": "mg",
        "label": "Sodium",
        "reason": (
            "This product is high in sodium under "
            "the child-focused nutrient profile."
        )
    }
}


def assess_child_food(
    nutrition: Any,
    user_age: int
) -> dict[str, Any]:

    # Child assessment only
    if user_age >= 18:
        return {
            "applicable": False,
            "population": "adult",
            "status": "not_applicable",
            "label": "Child assessment not applicable",
            "summary": (
                "The child-focused food profile is only used "
                "for users below 18 years."
            ),
            "flags": [],
            "source": {
                "authority": "WHO",
                "profile": "WHO Nutrient Profile Model for the South-East Asia Region",
                "source_year": 2017,
                "note": "FoodLens uses this as a screening framework only. Not a medical safety limit."
            }
        }

    per_100g = nutrition.per_100g

    flags = []

    for nutrient, rule in CHILD_THRESHOLDS_PER_100G.items():

        value = getattr(
            per_100g,
            nutrient,
            None
        )

        if value is None:
            continue

        threshold = rule["threshold"]

        if value >= threshold:
            flags.append({
                "nutrient": nutrient,
                "label": rule["label"],
                "value": value,
                "unit": rule["unit"],
                "threshold": threshold,
                "reason": rule["reason"]
            })

    # Determine overall screening status
    if len(flags) == 0:
        status = "no_major_flags"
        label = "No major child-profile flags"
        summary = (
            "No major nutrient flags were detected under "
            "the configured child-focused screening profile."
        )

    elif len(flags) == 1:
        status = "limit"
        label = "Limit for children"
        summary = (
            "This product has a nutrient level that reaches "
            "a child-focused screening threshold. Consider "
            "portion size and frequency of consumption."
        )

    else:
        status = "high_concern"
        label = "Higher concern for children"
        summary = (
            "This product reaches multiple child-focused "
            "nutrient screening thresholds. Portion size "
            "and consumption frequency are especially important."
        )

    return {
        "applicable": True,
        "population": "child",
        "age": user_age,
        "status": status,
        "label": label,
        "summary": summary,
        "flags": flags,
        "source": {
            "authority": "WHO",
            "profile": "WHO Nutrient Profile Model for the South-East Asia Region",
            "source_year": 2017,
            "note": (
                "These thresholds are used as a public-health screening "
                "framework and should not be interpreted as "
                "medical safety limits."
            )
        }
    }