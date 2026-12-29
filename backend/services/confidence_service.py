"""
confidence_service.py

Provides transparent data-quality and provenance metadata.

IMPORTANT — what this is and is not:
- This is a rule-based data-quality classification, NOT calibrated statistical confidence.
- "high" / "medium" / "low" describe source type and completeness, not probability of correctness.
- Do not interpret these levels as "85% accurate" — they are not.

Distinguishes:
- source_verified: Official database or authority references
- externally_reported: Directly reported by product manufacturer / database (Open Food Facts)
- ai_extracted: Multimodal OCR / vision model extraction (Groq)
- calculated: Derived or scaled values (e.g. per-serving calculation, projections)
- incomplete: Missing nutritional or ingredient components
"""

from typing import Any

RULES_VERSION = {
    "who_child_profile": "WHO Nutrient Profile Model for the South-East Asia Region (2017)",
    "icmr_rda_profile": "ICMR-National Institute of Nutrition RDA Guidelines (2020)",
    "codex_additives": "Codex General Standard for Food Additives (GSFA)",
    "foodlens_engine": "1.2.0"
}


def build_confidence_and_provenance(
    scan_type: str, # "barcode" or "image"
    product_nutrition: dict[str, Any] | None,
    source_info: dict[str, Any] | None = None,
    ingredients_text: str | None = None,
    ai_confidence: float | None = None
) -> dict[str, Any]:
    """
    Build structured data-quality, provenance, and completeness metadata.

    NOTE: The returned confidence_level ("high"/"medium"/"low") is a
    rule-based data-quality classification based on source type and the
    number of missing nutrients. It is NOT a calibrated statistical
    probability and must not be described as "X% accurate".
    """
    p_nutr = product_nutrition or {}
    nutrients_checked = [
        "energy_kcal", "protein_g", "carbohydrates_g", "total_sugar_g",
        "fat_g", "saturated_fat_g", "fiber_g", "sodium_mg"
    ]
    missing_nutrients = [k for k in nutrients_checked if p_nutr.get(k) is None]

    if scan_type == "barcode":
        data_source = "externally_reported"
        source_label = source_info.get("name", "Open Food Facts") if source_info else "Open Food Facts"
        reported_note = "Product information reported in external product database."
        confidence_level = "high" if len(missing_nutrients) <= 2 else "medium"
    else:
        data_source = "ai_extracted"
        source_label = "Packaging OCR & Vision AI"
        reported_note = "Nutrition values extracted by AI vision from label image."
        if ai_confidence is not None:
            confidence_level = "high" if ai_confidence >= 0.85 else ("medium" if ai_confidence >= 0.65 else "low")
        else:
            confidence_level = "medium"

    has_ingredients = bool(ingredients_text and ingredients_text.strip())

    return {
        "scan_type": scan_type,
        "data_provenance": {
            "nutrition_data": data_source,
            "source_name": source_label,
            "nutrient_references": "source_verified",
            "reference_authority": "ICMR-NIN (2020)",
            "child_screening_model": "source_verified",
            "child_model_authority": "WHO South-East Asia Region (2017)",
            "ingredient_evidence": "source_verified",
            "consumption_projection": "calculated"
        },
        "quality_metrics": {
            "confidence_level": confidence_level,
            "numeric_ai_confidence": ai_confidence,
            "has_ingredients_text": has_ingredients,
            "missing_nutrients": missing_nutrients,
            "missing_nutrients_count": len(missing_nutrients),
            "data_completeness": "complete" if (len(missing_nutrients) == 0 and has_ingredients) else "partial"
        },
        "rules_versioning": RULES_VERSION,
        "notes": reported_note
    }
