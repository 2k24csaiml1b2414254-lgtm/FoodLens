"""
test_extended_features.py

Tests for:
- User profile retrieval and Family/Child profiles management
- Scan history persistence, search, pagination, and deletion
- Saved foods (favorites) and duplicate prevention
- Product comparison (per 100g, per serving, factual differences, missing data handling)
- Better alternatives engine (sugar reduction, allergen exclusion, dietary preferences)
- Allergen and dietary preferences screening service
- Consumption tracking and daily totals
- "Why?" explainability generation
- Confidence and provenance metadata
- Feedback submissions
- User ownership validation and privacy controls
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from main import app
from database import get_db, SessionLocal
from models.user import User
from models.profile import Profile
from models.scan_history import ScanHistory
from models.saved_food import SavedFood
from models.consumption_record import ConsumptionRecord
from models.feedback_report import FeedbackReport

from services.allergen_service import check_allergens_and_preferences
from services.comparison_service import compare_products
from services.alternatives_service import find_better_alternatives
from services.explainability_service import build_why_explanations
from services.confidence_service import build_confidence_and_provenance


# ---------------------------------------------------------------------------
# 1. User & Family Profiles Tests
# ---------------------------------------------------------------------------

def test_get_user_profile_endpoint():
    """GET /api/users/{user_id} returns user data and primary profile info."""
    client = TestClient(app)
    # User 1 exists in seed
    response = client.get("/api/users/1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert "name" in data
    assert "profile_type" in data
    assert "family_profiles_count" in data


def test_get_user_profile_not_found():
    """GET /api/users/99999 returns 404."""
    client = TestClient(app)
    response = client.get("/api/users/99999")
    assert response.status_code == 404


def test_create_and_manage_family_profile():
    """POST, GET, PUT, and DELETE family profiles for an account."""
    client = TestClient(app)

    # 1. Create a child profile under User 1
    create_payload = {
        "name": "Aryan",
        "age": 8,
        "sex": "male",
        "height_cm": 125.0,
        "weight_kg": 26.0,
        "activity_level": "moderate",
        "goal": "general_health",
        "profile_type": "child",
        "dietary_preferences": ["vegetarian"],
        "allergens": ["peanuts"]
    }
    res = client.post("/api/users/1/profiles", json=create_payload)
    assert res.status_code == 201
    profile = res.json()["profile"]
    profile_id = profile["id"]
    assert profile["profile_type"] == "child"
    assert "peanuts" in profile["allergens"]

    # 2. List profiles
    res_list = client.get("/api/users/1/profiles")
    assert res_list.status_code == 200
    profiles = res_list.json()["profiles"]
    assert any(p["id"] == profile_id for p in profiles)

    # 3. Update profile
    update_payload = {"allergens": ["peanuts", "milk"]}
    res_up = client.put(f"/api/users/1/profiles/{profile_id}", json=update_payload)
    assert res_up.status_code == 200
    assert "milk" in res_up.json()["profile"]["allergens"]

    # 4. Delete profile
    res_del = client.delete(f"/api/users/1/profiles/{profile_id}")
    assert res_del.status_code == 200

    # 5. Verify deleted
    res_get = client.get(f"/api/users/1/profiles/{profile_id}")
    assert res_get.status_code == 404


def test_cannot_delete_primary_profile():
    """Attempting to delete a primary profile returns 400."""
    client = TestClient(app)
    res_list = client.get("/api/users/1/profiles")
    primary = next((p for p in res_list.json()["profiles"] if p["is_primary"]), None)
    if primary:
        res_del = client.delete(f"/api/users/1/profiles/{primary['id']}")
        assert res_del.status_code == 400


# ---------------------------------------------------------------------------
# 2. Saved Foods / Favorites Tests
# ---------------------------------------------------------------------------

def test_save_food_and_prevent_duplicates():
    """POST /api/saved-foods saves food and prevents duplicate favorites."""
    client = TestClient(app)
    payload = {
        "user_id": 1,
        "product_name": "Test Nut Spread",
        "brand": "Test Brand",
        "barcode": "9999999999991",
        "nutrition_summary": {"energy_kcal": 500, "total_sugar_g": 10}
    }

    # First save
    res1 = client.post("/api/saved-foods/", json=payload)
    assert res1.status_code in [200, 201]
    saved_id = res1.json()["saved_food_id"]

    # Duplicate save
    res2 = client.post("/api/saved-foods/", json=payload)
    assert res2.status_code in [200, 201]
    assert res2.json()["already_saved"] is True

    # List saved foods
    res_list = client.get("/api/saved-foods/1")
    assert res_list.status_code == 200
    assert any(item["id"] == saved_id for item in res_list.json()["saved_foods"])

    # Delete saved food
    res_del = client.delete(f"/api/saved-foods/1/{saved_id}")
    assert res_del.status_code == 200


def test_saved_food_ownership_check():
    """User A cannot delete User B's saved food."""
    client = TestClient(app)
    # Save food for User 1
    res = client.post("/api/saved-foods/", json={
        "user_id": 1,
        "product_name": "Private Food",
        "barcode": "8888888888882"
    })
    saved_id = res.json()["saved_food_id"]

    # User 2 tries to delete User 1's saved food
    res_unauth = client.delete(f"/api/saved-foods/2/{saved_id}")
    assert res_unauth.status_code == 404

    # Cleanup
    client.delete(f"/api/saved-foods/1/{saved_id}")


# ---------------------------------------------------------------------------
# 3. Product Comparison Service & Endpoint
# ---------------------------------------------------------------------------

def test_compare_products_service():
    """compare_products computes factual differences and handles missing data."""
    p1 = {
        "name": "Cereal A",
        "brand": "Brand 1",
        "per_100g": {"energy_kcal": 380, "total_sugar_g": 30.0, "sodium_mg": 200, "fiber_g": None}
    }
    p2 = {
        "name": "Cereal B",
        "brand": "Brand 2",
        "per_100g": {"energy_kcal": 360, "total_sugar_g": 12.0, "sodium_mg": 250, "fiber_g": 8.0}
    }

    result = compare_products([p1, p2])
    assert result["products_count"] == 2
    comp = result["nutrients_comparison"]

    sugar_row = next(r for r in comp if r["key"] == "total_sugar_g")
    assert sugar_row["diff_100g"] == -18.0
    assert "less total sugar" in sugar_row["diff_note"]

    # Missing fiber in p1 must not be treated as 0
    fiber_row = next(r for r in comp if r["key"] == "fiber_g")
    assert fiber_row["values_per_100g"][0] is None
    assert fiber_row["values_per_100g"][1] == 8.0
    assert fiber_row["diff_100g"] is None


def test_compare_products_endpoint():
    """POST /api/products/compare returns comparative analysis."""
    client = TestClient(app)
    payload = {
        "products": [
            {
                "name": "Snack 1",
                "brand": "Brand A",
                "per_100g": {"energy_kcal": 400, "total_sugar_g": 20, "sodium_mg": 100}
            },
            {
                "name": "Snack 2",
                "brand": "Brand B",
                "per_100g": {"energy_kcal": 350, "total_sugar_g": 5, "sodium_mg": 80}
            }
        ]
    }
    res = client.post("/api/products/compare", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "nutrients_comparison" in data
    assert len(data["products"]) == 2


# ---------------------------------------------------------------------------
# 4. Allergen & Dietary Preferences Screening
# ---------------------------------------------------------------------------

def test_allergen_screening_match():
    """Detects allergen when ingredient text contains user allergen."""
    res = check_allergens_and_preferences(
        ingredients_text="sugar, palm oil, hazelnuts (13%), skimmed milk powder",
        user_allergens=["tree_nuts", "milk"]
    )
    assert res["allergen_warning"] is True
    assert res["status"] == "match_detected"
    allergens_found = [m["allergen"] for m in res["allergen_matches"]]
    assert "tree_nuts" in allergens_found or "milk" in allergens_found


def test_dietary_preference_conflict():
    """Detects vegetarian conflict when animal fat or gelatin is present."""
    res = check_allergens_and_preferences(
        ingredients_text="sugar, glucose syrup, gelatin, citric acid",
        dietary_preferences=["vegetarian"]
    )
    assert res["dietary_warning"] is True
    assert res["status"] == "match_detected"
    assert any(c["preference"] == "vegetarian" for c in res["dietary_conflicts"])


def test_allergen_screening_empty_ingredients():
    """Returns incomplete status when ingredients text is missing."""
    res = check_allergens_and_preferences(
        ingredients_text="",
        user_allergens=["peanuts"]
    )
    assert res["status"] == "incomplete"
    assert "unavailable" in res["disclaimer"]


# ---------------------------------------------------------------------------
# 5. Better Alternatives Service
# ---------------------------------------------------------------------------

def test_find_better_alternatives():
    """Suggests alternatives with measurable sugar/saturated fat reduction."""
    current_product = {
        "name": "High Sugar Spread",
        "category": "spreads",
        "per_100g": {
            "energy_kcal": 540.0,
            "total_sugar_g": 56.0,
            "saturated_fat_g": 10.5,
            "sodium_mg": 50.0,
            "protein_g": 6.0
        }
    }
    alternatives = find_better_alternatives(
        current_product=current_product,
        user_profile={"goal": "lower_sugar", "allergens": []}
    )
    assert len(alternatives) > 0
    # Every alternative must have explicit reasons and explanation
    for alt in alternatives:
        assert len(alt["reasons"]) > 0
        assert alt["per_100g"]["total_sugar_g"] < 56.0


def test_alternatives_filters_allergens():
    """Excludes alternatives that contain user's allergen."""
    current_product = {
        "name": "High Sugar Spread",
        "per_100g": {"total_sugar_g": 50.0, "saturated_fat_g": 10.0}
    }
    # If user is allergic to tree nuts, almond butter must be excluded
    alts = find_better_alternatives(
        current_product=current_product,
        user_profile={"allergens": ["tree_nuts"]}
    )
    for alt in alts:
        assert "almond" not in alt["name"].lower()


# ---------------------------------------------------------------------------
# 6. Consumption Tracking
# ---------------------------------------------------------------------------

def test_consumption_logging_and_totals():
    """Log consumption, calculate daily totals, and delete record."""
    client = TestClient(app)

    payload = {
        "user_id": 1,
        "product_name": "Nutella Ferrero",
        "servings_consumed": 2.0,
        "estimated_nutrients": {
            "energy_kcal": 80.0,
            "total_sugar_g": 8.5,
            "sodium_mg": 6.5,
            "saturated_fat_g": 1.6,
            "protein_g": 1.0
        }
    }

    # Log consumption
    res_log = client.post("/api/consumption/", json=payload)
    assert res_log.status_code == 201
    rec_id = res_log.json()["record_id"]

    # Get consumption history and verify today totals
    res_hist = client.get("/api/consumption/1")
    assert res_hist.status_code == 200
    totals = res_hist.json()["today_totals"]
    assert totals["energy_kcal"] >= 160.0  # 80 * 2
    assert totals["servings_count"] >= 2.0

    # Delete record
    res_del = client.delete(f"/api/consumption/1/{rec_id}")
    assert res_del.status_code == 200


# ---------------------------------------------------------------------------
# 7. Explainability & Confidence Metadata
# ---------------------------------------------------------------------------

def test_why_explanations_generation():
    """build_why_explanations returns structured reasons for highlighted nutrients."""
    exps = build_why_explanations(
        product_name="Sample Food",
        nutrition_per_serving={"energy_kcal": 150, "sodium_mg": 250},
        personalized_analysis={
            "sodium": {
                "food_amount": 250,
                "food_unit": "mg",
                "daily_reference": 2000,
                "daily_reference_unit": "mg",
                "percentage": 12.5
            }
        },
        child_assessment=None,
        user_goal="lower_sodium"
    )
    assert len(exps) > 0
    sod_exp = next(e for e in exps if e["nutrient"] == "sodium")
    assert sod_exp["reason_type"] == "nutrient_reference"
    assert sod_exp["percentage"] == 12.5
    assert "lower sodium" in sod_exp["explanation"].lower()


def test_confidence_and_provenance_metadata():
    """build_confidence_and_provenance distinguishes data source and completeness."""
    meta = build_confidence_and_provenance(
        scan_type="barcode",
        product_nutrition={"energy_kcal": 500, "sodium_mg": 40},
        source_info={"name": "Open Food Facts"},
        ingredients_text="sugar, hazelnuts"
    )
    assert meta["scan_type"] == "barcode"
    assert meta["data_provenance"]["nutrition_data"] == "externally_reported"
    assert meta["data_provenance"]["nutrient_references"] == "source_verified"
    assert "who_child_profile" in meta["rules_versioning"]


# ---------------------------------------------------------------------------
# 8. Feedback Reporting
# ---------------------------------------------------------------------------

def test_submit_user_feedback():
    """POST /api/feedback saves user correction report for audit."""
    client = TestClient(app)
    payload = {
        "user_id": 1,
        "barcode": "3017624010701",
        "issue_type": "incorrect_ingredients",
        "message": "The packaging says 13% hazelnuts instead of 10%."
    }
    res = client.post("/api/feedback/", json=payload)
    assert res.status_code == 201
    assert "report_id" in res.json()


# ---------------------------------------------------------------------------
# 9. Scan History CRUD & Search
# ---------------------------------------------------------------------------

def test_scan_history_pagination_and_search():
    """GET /api/scans/history/{user_id} supports pagination, scan_type, and query search."""
    client = TestClient(app)
    # Ensure at least one scan exists by performing barcode analyze with mock
    mock_lookup = {
        "found": True,
        "barcode": "3017624010701",
        "product": {
            "name": "Nutella Ferrero",
            "brand": "Ferrero",
            "quantity": "400 g",
            "serving_size": "15 g",
            "ingredients": "sugar, palm oil, hazelnuts",
            "nutrition": {"energy_kcal": 539, "protein_g": 6.3, "sodium_mg": 43}
        },
        "source": {"name": "Open Food Facts", "type": "external_product_database"}
    }

    with patch("services.barcode_analysis_service.lookup_product_by_barcode", return_value=mock_lookup):
        client.post("/api/scans/barcode/3017624010701/analyze?user_id=1")

    # Fetch history
    res = client.get("/api/scans/history/1?page=1&limit=10")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] >= 1
    assert len(data["scans"]) >= 1

    first_scan = data["scans"][0]
    scan_id = first_scan["id"]

    # Search by query
    res_search = client.get("/api/scans/history/1?query=Ferrero")
    assert res_search.status_code == 200
    assert any(s["id"] == scan_id for s in res_search.json()["scans"])

    # Get single scan detail
    res_single = client.get(f"/api/scans/history/1/{scan_id}")
    assert res_single.status_code == 200
    assert res_single.json()["id"] == scan_id
    assert "analysis_result" in res_single.json()

    # Delete scan from history
    res_del = client.delete(f"/api/scans/history/1/{scan_id}")
    assert res_del.status_code == 200
