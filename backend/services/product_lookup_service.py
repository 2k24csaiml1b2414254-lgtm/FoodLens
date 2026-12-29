"""
product_lookup_service.py

Isolates external product database access (Open Food Facts API v3).

Architectural Notes & Limitations:
- Open Food Facts is an external, community-contributed data provider, not ground truth.
- The official Open Food Facts API is v3 (actively evolving and recommended for new integrations).
- Isolating this dependency in a dedicated service layer ensures external API schema changes
  do not leak into core FoodLens domain models or downstream analysis services.
- Data from this provider is explicitly tagged as 'externally_reported' in provenance metadata.
- FoodLens allows users to report inaccurate or missing data via the feedback reporting system.
"""

import requests

from services.product_nutrition_normalizer import normalize_product_nutrition
OPEN_FOOD_FACTS_URL = "https://world.openfoodfacts.org/api/v3/product"


def lookup_product_by_barcode(barcode: str):
    barcode = barcode.strip()

    if not barcode.isdigit():
        return {
            "found": False,
            "error": "Invalid barcode"
        }

    url = f"{OPEN_FOOD_FACTS_URL}/{barcode}"

    params = {
        "fields": (
            "code,"
            "product_name,"
            "brands,"
            "quantity,"
            "serving_size,"
            "categories,"
            "ingredients_text,"
            "nutriments,"
            "image_front_url,"
            "image_front_small_url"
        )
    }

    headers = {
        "User-Agent": "FoodLens/0.1 (foodlens-app)"
    }

    try:
        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=10
        )

        if response.status_code == 404:
            return {
                "found": False,
                "barcode": barcode,
                "message": "Product not found"
            }

        response.raise_for_status()

        data = response.json()

        if not data.get("product"):
            return {
                "found": False,
                "barcode": barcode,
                "message": "Product not found"
            }

        product = data["product"]

        return {
            "found": True,
            "barcode": barcode,
            "product": {
                "name": product.get("product_name"),
                "brand": product.get("brands"),
                "quantity": product.get("quantity"),
                "serving_size": product.get("serving_size"),
                "categories": product.get("categories"),
                "ingredients": product.get("ingredients_text"),
                "image": product.get("image_front_url"),
                "image_small": product.get("image_front_small_url"),
                "nutriments": product.get("nutriments", {}),
                "nutrition": normalize_product_nutrition
                (
                    product.get("nutriments", {})
                  )
            },
            "source": {
                "name": "Open Food Facts",
                "type": "external_product_database"
            }
        }

    except requests.RequestException as e:
        return {
            "found": False,
            "barcode": barcode,
            "error": "Product database unavailable"
        }