"""
test_barcode_analysis.py

Tests for barcode product lookup, nutrition normalization,
the barcode→NutritionData adapter, and the full analysis endpoint.

Run with:
    pytest backend/test_barcode_analysis.py -q
or from the backend folder:
    pytest test_barcode_analysis.py -q
"""

import pytest
from unittest.mock import patch, MagicMock

from services.barcode_analysis_service import (
    build_nutrition_from_product,
    analyze_ingredients_from_text,
    run_barcode_analysis,
    _parse_serving_size,
    _parse_quantity_grams,
    _derive_servings_per_pack,
)
from services.product_nutrition_normalizer import normalize_product_nutrition
from models.nutrition_schema import NutritionData


# ---------------------------------------------------------------------------
# 1. Barcode product lookup success
# ---------------------------------------------------------------------------

def test_lookup_product_success():
    """lookup_product_by_barcode returns found=True for a known barcode."""
    mock_response = {
        "product": {
            "product_name": "Nutella",
            "brands": "Ferrero",
            "quantity": "400 g",
            "serving_size": "15 g",
            "categories": "Spreads",
            "ingredients_text": "sugar, palm oil, hazelnuts",
            "image_front_url": "http://example.com/image.jpg",
            "image_front_small_url": "http://example.com/image_small.jpg",
            "nutriments": {
                "energy-kcal_100g": 539,
                "proteins_100g": 6.3,
                "carbohydrates_100g": 57.5,
                "sugars_100g": 56.3,
                "fat_100g": 30.9,
                "saturated-fat_100g": 10.6,
                "sodium_100g": 0.043,
            }
        }
    }

    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = mock_response
    mock_resp.raise_for_status = MagicMock()

    with patch("services.product_lookup_service.requests.get", return_value=mock_resp):
        from services.product_lookup_service import lookup_product_by_barcode
        result = lookup_product_by_barcode("3017624010701")

    assert result["found"] is True
    assert result["product"]["name"] == "Nutella"
    assert result["product"]["brand"] == "Ferrero"


# ---------------------------------------------------------------------------
# 2. Invalid barcode
# ---------------------------------------------------------------------------

def test_lookup_invalid_barcode():
    """Non-digit barcode returns found=False with error message."""
    from services.product_lookup_service import lookup_product_by_barcode
    result = lookup_product_by_barcode("NOT_A_BARCODE")
    assert result["found"] is False
    assert "invalid" in result.get("error", "").lower()


def test_lookup_empty_barcode():
    """Empty barcode returns found=False."""
    from services.product_lookup_service import lookup_product_by_barcode
    result = lookup_product_by_barcode("   ")
    assert result["found"] is False


# ---------------------------------------------------------------------------
# 3. Product not found
# ---------------------------------------------------------------------------

def test_lookup_product_not_found():
    """404 from Open Food Facts returns found=False."""
    mock_resp = MagicMock()
    mock_resp.status_code = 404

    with patch("services.product_lookup_service.requests.get", return_value=mock_resp):
        from services.product_lookup_service import lookup_product_by_barcode
        result = lookup_product_by_barcode("0000000000000")

    assert result["found"] is False


def test_lookup_empty_product_field():
    """Response with no product field returns found=False."""
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"product": None}
    mock_resp.raise_for_status = MagicMock()

    with patch("services.product_lookup_service.requests.get", return_value=mock_resp):
        from services.product_lookup_service import lookup_product_by_barcode
        result = lookup_product_by_barcode("1234567890123")

    assert result["found"] is False


# ---------------------------------------------------------------------------
# 4. Nutrition normalization
# ---------------------------------------------------------------------------

def test_normalize_product_nutrition_basic():
    """All standard fields are mapped correctly."""
    nutriments = {
        "energy-kcal_100g": 539,
        "proteins_100g": 6.3,
        "carbohydrates_100g": 57.5,
        "sugars_100g": 56.3,
        "fat_100g": 30.9,
        "saturated-fat_100g": 10.6,
        "sodium_100g": 0.043,
    }
    result = normalize_product_nutrition(nutriments)
    assert result["energy_kcal"] == 539
    assert result["protein_g"] == 6.3
    assert result["carbohydrates_g"] == 57.5
    assert result["total_sugar_g"] == 56.3
    assert result["fat_g"] == 30.9
    assert result["saturated_fat_g"] == 10.6


# ---------------------------------------------------------------------------
# 5. Sodium conversion: 0.043 g → 43 mg
# ---------------------------------------------------------------------------

def test_sodium_g_to_mg_conversion():
    """Sodium is converted from grams (Open Food Facts) to mg (FoodLens)."""
    nutriments = {"sodium_100g": 0.043}
    result = normalize_product_nutrition(nutriments)
    assert result["sodium_mg"] == pytest.approx(43.0, abs=0.01)


def test_sodium_zero():
    """Zero sodium is converted correctly."""
    result = normalize_product_nutrition({"sodium_100g": 0})
    assert result["sodium_mg"] == 0.0


# ---------------------------------------------------------------------------
# 6. Missing nutrient preservation — fiber and trans_fat stay None
# ---------------------------------------------------------------------------

def test_missing_fiber_preserved_as_none():
    """fiber_g is None when not present in nutriments."""
    result = normalize_product_nutrition({})
    assert result["fiber_g"] is None


def test_missing_trans_fat_preserved_as_none():
    """trans_fat_g is None when not present in nutriments."""
    result = normalize_product_nutrition({})
    assert result["trans_fat_g"] is None


def test_missing_added_sugar_preserved_as_none():
    """added_sugar_g is None when not present."""
    result = normalize_product_nutrition({})
    assert result["added_sugar_g"] is None


# ---------------------------------------------------------------------------
# 7. Barcode nutrition adapter — build_nutrition_from_product
# ---------------------------------------------------------------------------

def _make_product(serving_size="15 g", quantity="400 g"):
    return {
        "name": "Nutella",
        "brand": "Ferrero",
        "quantity": quantity,
        "serving_size": serving_size,
        "ingredients": "sugar, palm oil, hazelnuts",
        "nutrition": {
            "energy_kcal": 539.0,
            "protein_g": 6.3,
            "carbohydrates_g": 57.5,
            "total_sugar_g": 56.3,
            "added_sugar_g": None,
            "fat_g": 30.9,
            "saturated_fat_g": 10.6,
            "trans_fat_g": None,
            "fiber_g": None,
            "sodium_mg": 43.0,
        }
    }


def test_adapter_returns_nutrition_data():
    """build_nutrition_from_product returns a NutritionData instance."""
    product = _make_product()
    result = build_nutrition_from_product(product)
    assert isinstance(result, NutritionData)


def test_adapter_serving_size_parsed():
    """Serving size is correctly parsed from product string."""
    product = _make_product(serving_size="15 g")
    result = build_nutrition_from_product(product)
    assert result.serving_size_g == 15.0


def test_adapter_servings_per_pack_derived():
    """Servings per pack is derived from total quantity ÷ serving size."""
    product = _make_product(serving_size="15 g", quantity="400 g")
    result = build_nutrition_from_product(product)
    # 400 / 15 ≈ 26.67
    assert result.servings_per_pack == pytest.approx(26.67, abs=0.01)


def test_adapter_per_100g_values():
    """per_100g values match the normalized nutrition dict."""
    product = _make_product()
    result = build_nutrition_from_product(product)
    assert result.per_100g.energy_kcal == 539.0
    assert result.per_100g.sodium_mg == 43.0


def test_adapter_per_serving_scaled():
    """per_serving values are correctly scaled from per_100g × serving_size/100."""
    product = _make_product(serving_size="15 g")
    result = build_nutrition_from_product(product)
    expected_energy = round(539.0 * 15 / 100, 4)
    assert result.per_serving.energy_kcal == pytest.approx(expected_energy, abs=0.01)


def test_adapter_missing_fiber_none():
    """fiber_g remains None through the adapter."""
    product = _make_product()
    result = build_nutrition_from_product(product)
    assert result.per_100g.fiber_g is None
    assert result.per_serving.fiber_g is None


def test_adapter_missing_trans_fat_none():
    """trans_fat_g remains None through the adapter."""
    product = _make_product()
    result = build_nutrition_from_product(product)
    assert result.per_100g.trans_fat_g is None
    assert result.per_serving.trans_fat_g is None


def test_adapter_no_serving_size_uses_per_100g():
    """When serving_size is missing, per_serving is all-None (not a proxy for 100g)."""
    product = _make_product(serving_size=None)
    result = build_nutrition_from_product(product)
    assert result.serving_size_g is None
    # per_serving must be all-None — 100g is not a serving
    assert result.per_serving.energy_kcal is None
    assert result.per_serving.protein_g is None
    assert result.per_serving.sodium_mg is None
    # per_100g should still have the values
    assert result.per_100g.energy_kcal == 539.0


# ---------------------------------------------------------------------------
# 8. Serving size and quantity parsing helpers
# ---------------------------------------------------------------------------

def test_parse_serving_size_plain():
    assert _parse_serving_size("15 g") == 15.0

def test_parse_serving_size_no_space():
    assert _parse_serving_size("28g") == 28.0

def test_parse_serving_size_parenthesized():
    assert _parse_serving_size("1 tsp (5g)") == 5.0

def test_parse_serving_size_none():
    assert _parse_serving_size(None) is None

def test_parse_serving_size_unparseable():
    assert _parse_serving_size("1 cup") is None

def test_parse_quantity_grams_grams():
    assert _parse_quantity_grams("400 g") == 400.0

def test_parse_quantity_grams_kg():
    assert _parse_quantity_grams("1 kg") == 1000.0

def test_parse_quantity_grams_none():
    assert _parse_quantity_grams(None) is None

def test_derive_servings_per_pack():
    result = _derive_servings_per_pack("300 g", 15.0)
    assert result == pytest.approx(20.0)

def test_derive_servings_per_pack_missing_serving():
    assert _derive_servings_per_pack("300 g", None) is None


# ---------------------------------------------------------------------------
# 9. Barcode analysis endpoint — via run_barcode_analysis
# ---------------------------------------------------------------------------

def _make_mock_user(age=30, sex="male", weight_kg=70.0):
    user = MagicMock()
    user.id = 1
    user.age = age
    user.sex = sex
    user.weight_kg = weight_kg
    return user


def _make_mock_lookup_result():
    return {
        "found": True,
        "barcode": "3017624010701",
        "product": {
            "name": "Nutella",
            "brand": "Ferrero",
            "quantity": "400 g",
            "serving_size": "15 g",
            "categories": "Spreads",
            "ingredients": "sugar, palm oil, hazelnuts",
            "image": "http://example.com/img.jpg",
            "image_small": "http://example.com/img_s.jpg",
            "nutrition": {
                "energy_kcal": 539.0,
                "protein_g": 6.3,
                "carbohydrates_g": 57.5,
                "total_sugar_g": 56.3,
                "added_sugar_g": None,
                "fat_g": 30.9,
                "saturated_fat_g": 10.6,
                "trans_fat_g": None,
                "fiber_g": None,
                "sodium_mg": 43.0,
            }
        },
        "source": {"name": "Open Food Facts", "type": "external_product_database"}
    }


def test_run_barcode_analysis_success():
    """Full barcode analysis returns the expected top-level keys."""
    db = MagicMock()
    db.query.return_value.filter.return_value.all.return_value = []

    user = _make_mock_user()

    with patch(
        "services.barcode_analysis_service.lookup_product_by_barcode",
        return_value=_make_mock_lookup_result()
    ):
        result = run_barcode_analysis(
            barcode="3017624010701",
            user=user,
            packs_purchased=1.0,
            servings_per_day=1.0,
            db=db
        )

    assert result["found"] is True
    assert result["barcode"] == "3017624010701"
    assert "nutrition" in result
    assert "personalized_analysis" in result
    assert "consumption_projection" in result
    assert "insights" in result
    assert "ingredient_intelligence" in result
    assert "child_assessment" in result
    assert "validation" in result


def test_run_barcode_analysis_product_not_found():
    """Returns found=False when product lookup fails."""
    db = MagicMock()
    user = _make_mock_user()

    with patch(
        "services.barcode_analysis_service.lookup_product_by_barcode",
        return_value={"found": False, "barcode": "0000000000000", "message": "Product not found"}
    ):
        result = run_barcode_analysis(
            barcode="0000000000000",
            user=user,
            packs_purchased=1.0,
            servings_per_day=1.0,
            db=db
        )

    assert result["found"] is False


# ---------------------------------------------------------------------------
# 10. User validation — tested via the HTTP endpoint
# ---------------------------------------------------------------------------

def test_barcode_analyze_endpoint_invalid_user():
    """POST /api/scans/barcode/{barcode}/analyze returns 404 for unknown user_id."""
    from fastapi.testclient import TestClient
    from main import app
    from database import get_db

    mock_db = MagicMock()
    mock_db.query.return_value.filter.return_value.first.return_value = None

    def override_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_db
    client = TestClient(app)

    response = client.post(
        "/api/scans/barcode/3017624010701/analyze",
        params={"user_id": 9999, "packs_purchased": 1, "servings_per_day": 1}
    )

    app.dependency_overrides.clear()
    assert response.status_code == 404


def test_barcode_analyze_endpoint_invalid_barcode_format():
    """POST returns 400 for a non-digit barcode."""
    from fastapi.testclient import TestClient
    from main import app
    from database import get_db

    mock_db = MagicMock()
    mock_user = _make_mock_user()
    mock_db.query.return_value.filter.return_value.first.return_value = mock_user

    def override_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_db
    client = TestClient(app)

    response = client.post(
        "/api/scans/barcode/NOTABARCODE/analyze",
        params={"user_id": 1, "packs_purchased": 1, "servings_per_day": 1}
    )

    app.dependency_overrides.clear()
    assert response.status_code == 400


def test_barcode_analyze_endpoint_success():
    """POST returns 200 with full analysis payload for a valid barcode."""
    from fastapi.testclient import TestClient
    from main import app
    from database import get_db

    mock_db = MagicMock()
    mock_user = _make_mock_user()
    mock_db.query.return_value.filter.return_value.first.return_value = mock_user
    mock_db.query.return_value.filter.return_value.all.return_value = []

    def override_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_db
    client = TestClient(app)

    with patch(
        "services.barcode_analysis_service.lookup_product_by_barcode",
        return_value=_make_mock_lookup_result()
    ):
        response = client.post(
            "/api/scans/barcode/3017624010701/analyze",
            params={"user_id": 1, "packs_purchased": 1, "servings_per_day": 1}
        )

    app.dependency_overrides.clear()
    assert response.status_code == 200
    data = response.json()
    assert data["found"] is True
    assert data["barcode"] == "3017624010701"
    assert "nutrition" in data
    assert "personalized_analysis" in data
    assert "consumption_projection" in data


def test_barcode_analyze_endpoint_defaults():
    """POST succeeds when packs_purchased and servings_per_day use defaults."""
    from fastapi.testclient import TestClient
    from main import app
    from database import get_db

    mock_db = MagicMock()
    mock_user = _make_mock_user()
    mock_db.query.return_value.filter.return_value.first.return_value = mock_user
    mock_db.query.return_value.filter.return_value.all.return_value = []

    def override_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_db
    client = TestClient(app)

    with patch(
        "services.barcode_analysis_service.lookup_product_by_barcode",
        return_value=_make_mock_lookup_result()
    ):
        response = client.post(
            "/api/scans/barcode/3017624010701/analyze",
            params={"user_id": 1}
        )

    app.dependency_overrides.clear()
    assert response.status_code == 200
    data = response.json()
    assert data["found"] is True


def test_barcode_analyze_endpoint_product_not_found():
    """POST returns 404 when product is not found in database."""
    from fastapi.testclient import TestClient
    from main import app
    from database import get_db

    mock_db = MagicMock()
    mock_user = _make_mock_user()
    mock_db.query.return_value.filter.return_value.first.return_value = mock_user

    def override_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_db
    client = TestClient(app)

    with patch(
        "services.barcode_analysis_service.lookup_product_by_barcode",
        return_value={"found": False, "barcode": "0000000000000", "message": "Product not found"}
    ):
        response = client.post(
            "/api/scans/barcode/0000000000000/analyze",
            params={"user_id": 1}
        )

    app.dependency_overrides.clear()
    assert response.status_code == 404


def test_barcode_analyze_endpoint_service_unavailable():
    """POST returns 503 when external database is unavailable."""
    from fastapi.testclient import TestClient
    from main import app
    from database import get_db

    mock_db = MagicMock()
    mock_user = _make_mock_user()
    mock_db.query.return_value.filter.return_value.first.return_value = mock_user

    def override_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_db
    client = TestClient(app)

    with patch(
        "services.barcode_analysis_service.lookup_product_by_barcode",
        return_value={"found": False, "barcode": "3017624010701", "error": "Product database unavailable"}
    ):
        response = client.post(
            "/api/scans/barcode/3017624010701/analyze",
            params={"user_id": 1}
        )

    app.dependency_overrides.clear()
    assert response.status_code == 503



# ---------------------------------------------------------------------------
# 11. Ingredient text parsing
# ---------------------------------------------------------------------------

def test_ingredients_from_text_basic():
    """Parses a simple comma-separated ingredient string."""
    db = MagicMock()
    db.query.return_value.filter.return_value.all.return_value = []

    result = analyze_ingredients_from_text(
        db=db,
        ingredients_text="sugar, palm oil, hazelnuts"
    )

    names = [i["name"] for i in result["ingredients"]]
    assert any("sugar" in n.lower() for n in names)
    assert any("palm oil" in n.lower() for n in names)


def test_ingredients_from_text_detects_ins_code():
    """INS codes are detected in ingredient text."""
    db = MagicMock()
    db.query.return_value.filter.return_value.all.return_value = []

    result = analyze_ingredients_from_text(
        db=db,
        ingredients_text="emulsifier (INS 322), vanillin"
    )

    codes = [i["additive_code"] for i in result["ingredients"] if i.get("additive_code")]
    assert "INS 322" in codes


def test_ingredients_from_text_empty():
    """Empty ingredient string returns empty list without error."""
    db = MagicMock()
    result = analyze_ingredients_from_text(db=db, ingredients_text="")
    assert result["ingredients"] == []
    assert result["additives_found"] == 0


def test_ingredients_from_text_none():
    """None ingredient string returns empty list without error."""
    db = MagicMock()
    result = analyze_ingredients_from_text(db=db, ingredients_text=None)
    assert result["ingredients"] == []
