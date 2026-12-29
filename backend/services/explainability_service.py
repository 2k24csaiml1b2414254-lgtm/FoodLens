"""
explainability_service.py

Generates transparent, structured "Why?" explanations for every important
conclusion in FoodLens:
- Why specific nutrients are highlighted (vs reference, vs user goal)
- Why child-focused screening flagged specific components (WHO SEAR rules)
- Why ingredients or additives are flagged (official references/evidence)
- Why specific alternatives were proposed

Never generates unsupported explanations or medical claims.
"""

from typing import Any


def build_why_explanations(
    product_name: str | None,
    nutrition_per_serving: dict[str, Any],
    personalized_analysis: dict[str, Any],
    child_assessment: dict[str, Any] | None,
    user_goal: str | None = None,
    allergens_result: dict[str, Any] | None = None,
    ingredient_intelligence: dict[str, Any] | None = None
) -> list[dict[str, Any]]:
    """
    Produce structured explanation objects for the current food scan.
    """
    explanations: list[dict[str, Any]] = []

    # 1. Nutrient Reference Explanations
    for nutrient, data in (personalized_analysis or {}).items():
        if not data or not isinstance(data, dict):
            continue
        pct = data.get("percentage")
        food_amount = data.get("food_amount")
        unit = data.get("food_unit", "")
        ref = data.get("daily_reference")
        ref_unit = data.get("daily_reference_unit", "")

        if pct is not None and food_amount is not None and ref is not None:
            if nutrient == "sodium":
                msg = (
                    f"One serving contributes {food_amount} {unit} sodium, representing "
                    f"{pct}% of your configured daily reference ({ref} {ref_unit})."
                )
                if user_goal in ["lower_sodium", "general_health"] and pct >= 10:
                    msg += f" This is highlighted because your active goal is '{user_goal.replace('_', ' ')}' and one serving uses ≥10% of your daily limit."
                explanations.append({
                    "reason_type": "nutrient_reference",
                    "title": "Sodium Contribution",
                    "nutrient": "sodium",
                    "product_value": food_amount,
                    "unit": unit,
                    "reference_value": ref,
                    "percentage": pct,
                    "explanation": msg,
                    "source": "ICMR-NIN / WHO Dietary Reference"
                })

            elif nutrient == "protein":
                msg = (
                    f"One serving provides {food_amount} {unit} protein ({pct}% of your daily reference of {ref} {ref_unit})."
                )
                if user_goal in ["build_muscle", "higher_protein"]:
                    msg += f" Highlighted as part of your '{user_goal.replace('_', ' ')}' tracking."
                explanations.append({
                    "reason_type": "nutrient_reference",
                    "title": "Protein Contribution",
                    "nutrient": "protein",
                    "product_value": food_amount,
                    "unit": unit,
                    "reference_value": ref,
                    "percentage": pct,
                    "explanation": msg,
                    "source": "ICMR-NIN Dietary Reference"
                })

            elif nutrient == "fiber":
                explanations.append({
                    "reason_type": "nutrient_reference",
                    "title": "Dietary Fiber Contribution",
                    "nutrient": "fiber",
                    "product_value": food_amount,
                    "unit": unit,
                    "reference_value": ref,
                    "percentage": pct,
                    "explanation": f"One serving adds {food_amount} {unit} dietary fiber ({pct}% of your daily reference of {ref} {ref_unit}).",
                    "source": "ICMR-NIN Dietary Reference"
                })

    # 2. Child Assessment Flags
    if child_assessment and child_assessment.get("applicable"):
        flags = child_assessment.get("flags", [])
        for flag in flags:
            nutrient = flag.get("nutrient")
            val = flag.get("value")
            unit = flag.get("unit", "")
            thresh = flag.get("threshold")
            reason = flag.get("reason", "")
            explanations.append({
                "reason_type": "child_screening_flag",
                "title": f"Child Profile Screening: {flag.get('label', nutrient)}",
                "nutrient": nutrient,
                "product_value": val,
                "unit": unit,
                "threshold": thresh,
                "explanation": (
                    f"At {val} {unit}/100g, this product exceeds the WHO South-East Asia child screening threshold "
                    f"({thresh} {unit}/100g). {reason}"
                ),
                "source": "WHO South-East Asia Region Nutrient Profile Model (2017)",
                "disclaimer": "This is a public health nutrient profile screening model, not a medical safety limit."
            })

    # 3. Additive Reference Explanations
    if ingredient_intelligence:
        explanations_list = ingredient_intelligence.get("explanations", [])
        for item in explanations_list:
            code = item.get("additive_code")
            name = item.get("official_name") or item.get("name")
            desc = item.get("description")
            func = item.get("functional_class")
            if code and (desc or func):
                explanations.append({
                    "reason_type": "additive_reference",
                    "title": f"Additive Reference: {code} ({name})",
                    "additive_code": code,
                    "explanation": f"{code} ({name}) is classified as a '{func or 'food additive'}'. {desc or ''}",
                    "source": item.get("evidence", {}).get("authority", "FSSAI / Codex Alimentarius")
                })

    # 4. Allergen Matches
    if allergens_result and allergens_result.get("allergen_warning"):
        for m in allergens_result.get("allergen_matches", []):
            explanations.append({
                "reason_type": "allergen_detection",
                "title": f"Potential Allergen Match: {m.get('allergen')}",
                "matched_term": m.get("matched_term"),
                "explanation": m.get("note"),
                "source": "Package Ingredients List Screening"
            })

    return explanations
