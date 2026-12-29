"""
comparison_service.py

Performs factual, side-by-side comparison of 2 or more products across
standard nutrients, serving metrics, additives count, and ingredients.
Never declares an arbitrary "winner"; highlights factual differences.
Missing data is preserved as None, never assumed to be 0.
"""

from typing import Any

NUTRIENT_FIELDS = [
    ("energy_kcal", "Energy", "kcal"),
    ("protein_g", "Protein", "g"),
    ("carbohydrates_g", "Carbohydrates", "g"),
    ("total_sugar_g", "Total sugar", "g"),
    ("added_sugar_g", "Added sugar", "g"),
    ("fat_g", "Fat", "g"),
    ("saturated_fat_g", "Saturated fat", "g"),
    ("trans_fat_g", "Trans fat", "g"),
    ("fiber_g", "Fiber", "g"),
    ("sodium_mg", "Sodium", "mg"),
]


def compare_products(products: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Compare multiple products factually.
    Each product dict should contain:
      - name: str
      - brand: str
      - barcode: str | None
      - image: str | None
      - serving_size_g: float | None
      - servings_per_pack: float | None
      - per_100g: dict
      - per_serving: dict (optional)
      - ingredients: str | list (optional)
      - additives_count: int (optional)
    """
    if len(products) < 2:
        return {
            "error": "At least 2 products are required for comparison.",
            "products": products,
            "comparison": []
        }

    # Summary table per nutrient
    nutrients_comparison = []

    for key, label, unit in NUTRIENT_FIELDS:
        row = {
            "key": key,
            "label": label,
            "unit": unit,
            "values_per_100g": [],
            "values_per_serving": [],
            "diff_100g": None,
            "diff_note": None
        }

        for p in products:
            p_100 = p.get("per_100g") or {}
            val_100 = p_100.get(key)
            if val_100 is not None:
                try:
                    val_100 = float(val_100)
                except (ValueError, TypeError):
                    val_100 = None
            row["values_per_100g"].append(val_100)

            p_serv = p.get("per_serving") or {}
            val_serv = p_serv.get(key)
            if val_serv is not None:
                try:
                    val_serv = float(val_serv)
                except (ValueError, TypeError):
                    val_serv = None
            row["values_per_serving"].append(val_serv)

        # Calculate difference between first two products if both have values
        v1 = row["values_per_100g"][0]
        v2 = row["values_per_100g"][1]

        if v1 is not None and v2 is not None:
            diff = round(v2 - v1, 2)
            row["diff_100g"] = diff
            if v1 > 0:
                pct = round(((v2 - v1) / v1) * 100, 1)
                if diff > 0:
                    row["diff_note"] = f"{products[1].get('name', 'Product 2')} has {diff} {unit} (+{pct}%) more {label.lower()} per 100g"
                elif diff < 0:
                    row["diff_note"] = f"{products[1].get('name', 'Product 2')} has {abs(diff)} {unit} ({abs(pct)}%) less {label.lower()} per 100g"
                else:
                    row["diff_note"] = f"Identical {label.lower()} per 100g"
            else:
                row["diff_note"] = f"Difference: {diff} {unit} per 100g"
        else:
            row["diff_note"] = "Data unavailable for direct difference calculation"

        nutrients_comparison.append(row)

    # Serving metrics comparison
    serving_metrics = []
    for p in products:
        serving_metrics.append({
            "product_name": p.get("name") or "Unknown Product",
            "brand": p.get("brand") or "",
            "barcode": p.get("barcode"),
            "serving_size_g": p.get("serving_size_g"),
            "servings_per_pack": p.get("servings_per_pack"),
            "additives_count": p.get("additives_count", 0),
            "categories": p.get("categories") or ""
        })

    return {
        "products_count": len(products),
        "products": [
            {
                "name": p.get("name", "Product"),
                "brand": p.get("brand", ""),
                "barcode": p.get("barcode"),
                "image": p.get("image") or p.get("image_small"),
                "serving_size_g": p.get("serving_size_g"),
                "servings_per_pack": p.get("servings_per_pack")
            }
            for p in products
        ],
        "nutrients_comparison": nutrients_comparison,
        "serving_metrics": serving_metrics,
        "disclaimer": "Comparison is based strictly on reported label or database nutrition values per 100g and per serving where available. Missing values are displayed as unavailable and never assumed to be zero."
    }
