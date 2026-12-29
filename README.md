# FoodLens — AI-Powered Food Intelligence Platform

> Scan a barcode or photograph a food label. FoodLens turns it into personalized nutrition analysis, ingredient intelligence, consumption projection, and child-safety screening — driven by your unique health profile.

---

## Table of Contents

1. [What is FoodLens?](#1-what-is-foodlens)
2. [Tech Stack](#2-tech-stack)
3. [Project Structure](#3-project-structure)
4. [File-by-File Reference](#4-file-by-file-reference)
   - [Backend Entry](#41-backend-entry)
   - [Database](#42-database)
   - [Models](#43-models)
   - [Routes](#44-routes)
   - [Services](#45-services)
   - [Tests](#46-tests)
   - [Frontend](#47-frontend)
5. [Architecture & Data Flow](#5-architecture--data-flow)
6. [All API Endpoints](#6-all-api-endpoints)
7. [Barcode Workflow (End-to-End)](#7-barcode-workflow-end-to-end)
8. [Image Label Workflow (End-to-End)](#8-image-label-workflow-end-to-end)
9. [Nutrition Normalization Logic](#9-nutrition-normalization-logic)
10. [Personalization Engine](#10-personalization-engine)
11. [Ingredient Intelligence Pipeline](#11-ingredient-intelligence-pipeline)
12. [Child Food Assessment (WHO SEAR)](#12-child-food-assessment-who-sear)
13. [Allergen & Dietary Screening](#13-allergen--dietary-screening)
14. [Explainability System ("Why?")](#14-explainability-system-why)
15. [Confidence & Provenance](#15-confidence--provenance)
16. [Product Comparison Feature](#16-product-comparison-feature)
17. [Alternatives Engine (Explicit Comparison Criteria)](#17-alternatives-engine-explicit-comparison-criteria)
18. [Family Profiles](#18-family-profiles)
19. [Scan History](#19-scan-history)
20. [Saved Foods & Favorites](#20-saved-foods--favorites)
21. [Consumption Logging](#21-consumption-logging)
22. [Feedback & Data Correction](#22-feedback--data-correction)
23. [Frontend Architecture](#23-frontend-architecture)
24. [Running the Project](#24-running-the-project)
25. [Environment Variables](#25-environment-variables)
26. [Seeding Reference Data](#26-seeding-reference-data)
27. [Test Suite](#27-test-suite)
28. [Key Design Decisions](#28-key-design-decisions)
29. [Interview Quick-Reference](#29-interview-quick-reference)

---

## 1. What is FoodLens?

FoodLens is a full-stack consumer food intelligence platform with two input modes:

| Input | How it works |
|---|---|
| **Barcode scan** | Camera (native BarcodeDetector API) or manual numeric entry |
| **Label photo** | JPG / PNG / WEBP upload → AI vision extraction |

Both inputs run through the **exact same analysis pipeline** and produce the same structured result:

- Normalized per-100g and per-serving nutrition values
- Mathematical validation of label consistency
- User-specific daily nutrient reference comparison
- Consumption projection (daily intake + pack duration)
- Ingredient identification with INS/E-number evidence
- WHO SEAR child-safety screening (for users under 18)
- Allergen and dietary preference screening
- Explainable AI "Why?" rationale for every finding
- Confidence and data provenance metadata
- Side-by-side product comparison
- Alternative product suggestions satisfying explicit measurable criteria (no arbitrary health scores)

---

## 2. Tech Stack

| Layer | Technology |
|---|---|
| Backend framework | FastAPI (Python 3.12) |
| Database | SQLite via SQLAlchemy ORM |
| Data validation | Pydantic v2 |
| AI / Vision | Groq API (multimodal LLM for label extraction) |
| OCR | Tesseract OCR (via pytesseract) |
| External product data | Open Food Facts REST API v3 |
| Image processing | Pillow |
| Testing | pytest + unittest.mock |
| Frontend | Vanilla HTML/CSS/JS (single file) |
| Barcode scanning | Native Browser BarcodeDetector API |

---

## 3. Project Structure

```
FoodLens/
├── backend/
│   ├── main.py                      ← FastAPI app entry point
│   ├── database.py                  ← SQLAlchemy engine, session, Base
│   ├── requirements.txt             ← Python dependencies
│   ├── pytest.ini                   ← pytest configuration
│   ├── seed_data.py                 ← Seeds nutrient reference data (ICMR-NIN)
│   ├── seed_ingredient_data.py      ← Seeds INS/additive reference database
│   ├── foodlens.db                  ← SQLite database (auto-created)
│   │
│   ├── models/
│   │   ├── __init__.py              ← Imports all models for table creation
│   │   ├── user.py                  ← User account table
│   │   ├── user_schema.py           ← Pydantic schemas: UserCreate, ProfileCreate, ProfileUpdate
│   │   ├── profile.py               ← Family/household profile table
│   │   ├── nutrition_schema.py      ← Core Pydantic: NutritionData, NutrientValues
│   │   ├── nutrient_reference.py    ← Daily reference values table (ICMR-NIN)
│   │   ├── ingredient_reference.py  ← INS/additive verified reference table
│   │   ├── scan_history.py          ← Scan audit log table
│   │   ├── saved_food.py            ← User favorites table
│   │   ├── consumption_record.py    ← Daily intake log table
│   │   └── feedback_report.py       ← User data correction reports table
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── users.py                 ← User CRUD + family profile management
│   │   ├── scans.py                 ← Barcode + image upload analysis endpoints
│   │   ├── products.py              ← Product comparison + alternatives
│   │   ├── saved_foods.py           ← Favorites CRUD
│   │   ├── consumption.py           ← Daily intake log CRUD
│   │   └── feedback.py              ← Feedback submission
│   │
│   ├── services/
│   │   ├── product_lookup_service.py        ← Open Food Facts API integration
│   │   ├── product_nutrition_normalizer.py  ← OFacts → FoodLens unit normalization
│   │   ├── barcode_analysis_service.py      ← Barcode → full analysis adapter
│   │   ├── ocr_service.py                   ← Tesseract OCR text extraction
│   │   ├── ocr_normalizer.py                ← OCR text cleanup
│   │   ├── image_service.py                 ← Image preprocessing (Pillow)
│   │   ├── nutrition_ai_extractor.py        ← Groq vision API extraction
│   │   ├── nutrition_converter.py           ← AI result → NutritionData schema
│   │   ├── nutrition_parser.py              ← Raw text → structured nutrition
│   │   ├── nutrition_table_parser.py        ← Table-layout parser
│   │   ├── nutrition_region_service.py      ← Region detection
│   │   ├── nutrition_validation_service.py  ← Per-100g vs per-serving math check
│   │   ├── nutrition_value_recovery.py      ← Recover missing values from serving
│   │   ├── nutrient_reference_service.py    ← Fetch user's daily references from DB
│   │   ├── food_analysis_service.py         ← Compare nutrition to references
│   │   ├── food_insight_service.py          ← Generate human-readable insights
│   │   ├── consumption_service.py           ← Project daily/total nutrient exposure
│   │   ├── ingredient_ai_extractor.py       ← Groq AI ingredient extraction
│   │   ├── ingredient_normalizer.py         ← Clean/standardize ingredient names
│   │   ├── ingredient_reference_service.py  ← DB lookup for INS additive codes
│   │   ├── ingredient_explanation_service.py← Build evidence explanations
│   │   ├── ingredient_intelligence_service.py← Full ingredient pipeline (image)
│   │   ├── child_food_assessment_service.py ← WHO SEAR child nutrient profiling
│   │   ├── allergen_service.py              ← Allergen + dietary screening
│   │   ├── explainability_service.py        ← "Why?" rationale generator
│   │   ├── confidence_service.py            ← Confidence level + provenance
│   │   ├── comparison_service.py            ← Side-by-side product comparison
│   │   └── alternatives_service.py          ← Better product recommendations
│   │
│   └── test_*.py                    ← Test files (see Section 27)
│
└── frontend/
    └── index.html                   ← Complete single-file frontend application
```

---

## 4. File-by-File Reference

### 4.1 Backend Entry

#### `backend/main.py`
- Creates FastAPI app with CORS (allows all origins for development).
- Calls `Base.metadata.create_all(bind=engine)` on startup — creates all DB tables automatically.
- Registers 6 routers: `users`, `scans`, `saved_foods`, `products`, `consumption`, `feedback`.
- Exposes `/` (health check) and `/health` endpoints.

#### `backend/database.py`
- Creates SQLite engine at `./foodlens.db` with `check_same_thread=False`.
- `SessionLocal` = SQLAlchemy session factory.
- `Base` = declarative base for all ORM models.
- `get_db()` = FastAPI dependency that yields a DB session and closes it after each request.

#### `backend/requirements.txt`
Key dependencies:
```
fastapi, uvicorn, sqlalchemy, pydantic, python-multipart
pillow, pytesseract, groq
requests, pytest, httpx
```

#### `backend/pytest.ini`
```ini
[pytest]
testpaths = .
python_files = test_barcode_analysis.py test_extended_features.py
filterwarnings = ignore::DeprecationWarning
```
Prevents `test_groq.py`, `testn_ocr.py` etc. (integration tests that require live API keys) from running in the automated suite.

---

### 4.2 Database

#### `backend/database.py`
```python
DATABASE_URL = "sqlite:///./foodlens.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

---

### 4.3 Models

#### `models/user.py` — `User` table
| Column | Type | Notes |
|---|---|---|
| `id` | Integer PK | Auto-increment |
| `name` | String | Required |
| `age` | Integer | Required, used for nutrient reference lookup |
| `sex` | String | `"male"` / `"female"` / `"other"` |
| `height_cm` | Float | |
| `weight_kg` | Float | Used for protein reference (g/kg body weight) |
| `activity_level` | String | `sedentary` / `light` / `moderate` / `active` / `very_active` |
| `goal` | String | `maintain_weight` / `lose_weight` / `build_muscle` etc. |
| `created_at` | DateTime | Auto |

#### `models/profile.py` — `Profile` table
Supports multiple household members per user.
| Column | Type | Notes |
|---|---|---|
| `id` | Integer PK | |
| `user_id` | FK → users | CASCADE delete |
| `name` | String | Member name |
| `age`, `sex`, `height_cm`, `weight_kg` | | Same as User |
| `activity_level`, `goal` | String | |
| `profile_type` | String | `"adult"` / `"child"` / `"family_member"` |
| `dietary_preferences` | JSON | e.g. `["vegetarian", "vegan"]` |
| `allergens` | JSON | e.g. `["milk", "peanuts", "gluten"]` |
| `is_primary` | Boolean | One per user — main account profile |

#### `models/nutrition_schema.py` — Core Pydantic schemas
```python
class NutrientValues(BaseModel):
    energy_kcal: Optional[float] = None
    protein_g: Optional[float] = None
    carbohydrates_g: Optional[float] = None
    total_sugar_g: Optional[float] = None
    added_sugar_g: Optional[float] = None
    fat_g: Optional[float] = None
    saturated_fat_g: Optional[float] = None
    trans_fat_g: Optional[float] = None
    fiber_g: Optional[float] = None
    sodium_mg: Optional[float] = None

class NutritionData(BaseModel):
    serving_size_g: Optional[float] = None
    servings_per_pack: Optional[float] = None
    per_100g: NutrientValues
    per_serving: NutrientValues
```
**Critical rule**: All fields are `Optional`. Missing values are `None`, never `0`.

#### `models/nutrient_reference.py` — `NutrientReference` table
Stores ICMR-NIN recommended daily values, indexed by `(nutrient, sex, min_age, max_age)`.
Used by `nutrient_reference_service.py` to get user-specific targets.

#### `models/ingredient_reference.py` — `IngredientReference` table
Stores INS additive codes with official name, synonym, functional class, description, authority, source year, and source URL.
Seeded from `seed_ingredient_data.py`.

#### `models/scan_history.py` — `ScanHistory` table
| Column | Type | Notes |
|---|---|---|
| `id` | Integer PK | |
| `user_id` | FK → users | CASCADE |
| `profile_id` | FK → profiles | SET NULL |
| `scan_type` | String | `"barcode"` or `"image"` |
| `barcode` | String | Nullable, indexed |
| `product_name`, `brand` | String | |
| `image_url` | String | |
| `serving_size_g`, `servings_per_pack` | Float | |
| `nutrition_data` | JSON | Full `NutritionData` dict |
| `ingredients_text` | Text | |
| `analysis_result` | JSON | **Full result snapshot** |
| `confidence_metadata` | JSON | |
| `source` | JSON | |
| `created_at` | DateTime | Indexed |

#### `models/saved_food.py` — `SavedFood` table
Unique constraint on `(user_id, barcode, product_name)` — prevents duplicate saves.

#### `models/consumption_record.py` — `ConsumptionRecord` table
Stores timestamped serving logs with `estimated_nutrients` JSON for daily totals.

#### `models/feedback_report.py` — `FeedbackReport` table
`issue_type` ∈ `{incorrect_nutrition, missing_ingredients, incorrect_barcode, wrong_serving_size, other}`.

---

### 4.4 Routes

#### `routes/users.py`
- `POST /api/users/` — Create user + auto-creates primary `Profile`.
- `GET /api/users/{user_id}` — Get user info + primary profile (auto-creates if missing).
- `GET /api/users/{user_id}/nutrient-references` — Fetch personalized daily references.
- `POST /api/users/{user_id}/profiles` — Add family member.
- `GET /api/users/{user_id}/profiles` — List all profiles (ensures at least one exists).
- `GET /api/users/{user_id}/profiles/{profile_id}` — Get single profile.
- `PUT /api/users/{user_id}/profiles/{profile_id}` — Update profile. Auto-sets `profile_type="child"` if `age < 18`.
- `DELETE /api/users/{user_id}/profiles/{profile_id}` — Delete (cannot delete primary profile).

#### `routes/scans.py`
**Most complex route file.**

- `GET /api/scans/barcode/{barcode}` — Product lookup only. Returns product + normalized nutrition.
- `POST /api/scans/barcode/{barcode}/analyze` — Full pipeline:
  1. Validate barcode format (digits only, non-empty)
  2. Validate `packs_purchased > 0` and `servings_per_day > 0`
  3. Validate user exists
  4. Resolve active profile (by `profile_id` query param, or primary profile)
  5. Build `ProfileUserProxy` with profile's age/weight/goal for child-accurate analysis
  6. Call `run_barcode_analysis()`
  7. Return 404 (not found) or 503 (unavailable) if product not found
  8. Run allergen screening, explainability, confidence, alternatives
  9. Auto-save to `ScanHistory`
- `POST /api/scans/upload` — Image label analysis pipeline (15 steps, see Section 8)
- `GET /api/scans/history/{user_id}` — Paginated history with search + type filter
- `GET /api/scans/history/{user_id}/{scan_id}` — Full stored analysis
- `DELETE /api/scans/history/{user_id}/{scan_id}` — Delete with ownership check

#### `routes/products.py`
- `POST /api/products/compare` — Accept `scan_ids`, `barcodes`, or direct `products` list. Resolves all to a normalized list and calls `compare_products()`. Requires ≥ 2 products.
- `GET /api/products/{barcode}/alternatives` — Lookup product + find better alternatives filtered by user allergens/diet.

#### `routes/saved_foods.py`
- `POST /api/saved-foods/` — Save food. Checks for existing entry by name (+ barcode if present). Returns `{already_saved: true}` instead of error on duplicate.
- `GET /api/saved-foods/{user_id}` — Returns `{total_saved, saved_foods: [...]}`.
- `DELETE /api/saved-foods/{user_id}/{saved_food_id}` — Ownership check.

#### `routes/consumption.py`
- `POST /api/consumption/` — Log intake record.
- `GET /api/consumption/{user_id}` — Returns history + `today_totals` (energy, sugar, sodium, saturated fat, protein, servings count).
- `DELETE /api/consumption/{user_id}/{record_id}` — Ownership check.

#### `routes/feedback.py`
- `POST /api/feedback/` — Submit correction. Stores in `FeedbackReport` table.

---

### 4.5 Services

#### `services/product_lookup_service.py`
- Calls `https://world.openfoodfacts.org/api/v3/product/{barcode}`
- Requested fields: `code, product_name, brands, quantity, serving_size, categories, ingredients_text, nutriments, image_front_url, image_front_small_url`
- Returns `{found: bool, product: {...}, source: {...}}` or error dict
- Calls `normalize_product_nutrition()` on raw `nutriments`
- Catches `requests.RequestException` → returns `{"error": "Product database unavailable"}`
- **Architectural isolation & external-data limitation**: Isolates the Open Food Facts external integration. Open Food Facts is an actively evolving, community-maintained external data provider (using official API v3), not ground truth. FoodLens preserves source provenance (`externally_reported`) and enables users to submit corrections through the feedback reporting system.

#### `services/product_nutrition_normalizer.py`
Converts Open Food Facts `nutriments` object to FoodLens schema:
```python
def normalize_product_nutrition(nutriments):
    sodium_g = nutriments.get("sodium_100g") or nutriments.get("sodium")
    sodium_mg = round(float(sodium_g) * 1000, 2) if sodium_g is not None else None
    return {
        "energy_kcal": nutriments.get("energy-kcal_100g"),
        "protein_g":   nutriments.get("proteins_100g"),
        "carbohydrates_g": nutriments.get("carbohydrates_100g"),
        "total_sugar_g":   nutriments.get("sugars_100g"),
        "added_sugar_g":   nutriments.get("added-sugars_100g"),
        "fat_g":           nutriments.get("fat_100g"),
        "saturated_fat_g": nutriments.get("saturated-fat_100g"),
        "trans_fat_g":     nutriments.get("trans-fat_100g"),
        "fiber_g":         nutriments.get("fiber_100g"),
        "sodium_mg":       sodium_mg,
    }
```
Key: prefers `*_100g` suffix keys, falls back to non-suffixed. Sodium converted g→mg.

#### `services/barcode_analysis_service.py`
The central adapter that turns a barcode into a complete FoodLens result.

**Functions:**
- `_safe_float(value)` — Returns float or None, never coerces to 0
- `_parse_serving_size(serving_str)` — Extracts grams from strings like `"15 g"`, `"1 tsp (5g)"`
- `_parse_quantity_grams(quantity_str)` — Parses `"400 g"`, `"1 kg"` → float grams
- `_derive_servings_per_pack(quantity_str, serving_size_g)` — Computes `total_g / serving_g`
- `_scale(value, serving_size_g)` — `round(value * serving_size_g / 100, 4)`
- `build_nutrition_from_product(product)` → `NutritionData` — Converts flat nutrition dict to nested schema
- `analyze_ingredients_from_text(db, ingredients_text)` — Runs ingredient pipeline on plain text (no AI needed)
- `_parse_ingredients_text(text)` — Splits comma/semicolon string, detects inline `INS 322` codes
- `run_barcode_analysis(barcode, user, packs_purchased, servings_per_day, db)` → full result dict

#### `services/nutrition_validation_service.py`
For each nutrient, validates that `per_serving ≈ per_100g × serving_size / 100`:
- Error ≤ 5% → `"valid"`
- Error 5–15% → `"warning"` (normal label rounding)
- Error > 15% → `"suspicious"`
- Missing data → `"insufficient_data"`

#### `services/nutrient_reference_service.py`
```python
def get_user_references(db, age, sex, weight_kg):
    references = db.query(NutrientReference).filter(
        NutrientReference.min_age <= age,
        NutrientReference.max_age >= age,
        func.lower(NutrientReference.sex).in_([sex.lower(), "all"])
    ).all()
    # Protein is weight-based: value = weight_kg * reference_value
```

#### `services/food_analysis_service.py`
Compares `nutrition.per_serving` against user's daily references:
```python
percentage = (food_value / reference_value) * 100
```
Returns `{protein: {food_amount, food_unit, daily_reference, percentage}, fiber: {...}, sodium: {...}}`

#### `services/consumption_service.py`
```python
total_servings = servings_per_pack * packs_purchased
estimated_days = total_servings / servings_per_day
daily_nutrients[nutrient] = amount * servings_per_day
total_nutrients[nutrient] = amount * total_servings
```

#### `services/food_insight_service.py`
Generates human-readable insight messages in 4 categories:
1. `daily_reference_contribution` — "One serving provides X g of protein, which is Y% of the configured daily reference."
2. `consumption_duration` — "At N servings/day, X packs last ~Y days."
3. `daily_exposure` — "This product contributes ~Xg fiber per day."
4. `total_purchased_exposure` — Total nutrient intake across entire purchase.

#### `services/ingredient_intelligence_service.py`
Full ingredient pipeline for **image** scans:
1. `extract_ingredients_from_image(image_path)` — Groq AI extraction
2. `normalize_ingredients(ai_result)` — Clean names, normalize additive codes
3. `get_additive_references(db, additive_codes)` — DB lookup for INS codes
4. Enrich each ingredient with reference data
5. `build_ingredient_explanations(enriched)` — Generate explanation objects

#### `services/ingredient_normalizer.py`
- `normalize_ingredient_name(name)` — Strips extra whitespace, normalizes parentheses
- `normalize_additive_code(code)` — Converts `"ins319"`, `"INS-319"` → `"INS 319"`

#### `services/ingredient_reference_service.py`
- `get_additive_reference(db, additive_code)` — Single INS code lookup
- `get_additive_references(db, additive_codes)` — Batch lookup, returns dict keyed by code

#### `services/ingredient_explanation_service.py`
`build_additive_explanation(ingredient)` produces:
- If no additive code: `{has_reference: false, explanation: null}`
- If code but no DB record: explains that FoodLens doesn't have a verified reference yet
- If full record: `{official_name, synonym, functional_class, description, evidence: {authority, source_year, source_url}}`

#### `services/child_food_assessment_service.py`
WHO South-East Asia Region Nutrient Profile Model (2017), used by FoodLens as a screening framework (not a medical safety limit). Thresholds per 100g:
```python
CHILD_THRESHOLDS_PER_100G = {
    "saturated_fat_g": {"threshold": 3.5, ...},
    "total_sugar_g":   {"threshold": 9.0, ...},
    "sodium_mg":       {"threshold": 350.0, ...},
}
```
Only runs if `user_age < 18`. Returns status: `no_major_flags` / `limit` / `high_concern`.

#### `services/allergen_service.py`
Scans ingredients text using word-boundary regex for:
- 9 allergen groups: milk, peanuts, tree_nuts, soy, gluten, eggs, fish, shellfish, sesame
- Vegetarian check (NON_VEG_KEYWORDS list)
- Vegan check (ANIMAL_DERIVED_KEYWORDS list)
- **Key safety rule**: Missing ingredient text → returns `status: "incomplete"` with explicit disclaimer. Never assumes clear.

#### `services/explainability_service.py`
`build_why_explanations(...)` generates structured explanation objects with:
- `reason_type` ∈ `{nutrient_reference, child_screening_flag, additive_reference, allergen_detection}`
- `title`, `explanation`, `source`, `disclaimer`
- User goal context: e.g. if goal is `"lower_sodium"` and sodium ≥ 10% of daily ref, adds extra message.

#### `services/confidence_service.py`
Rule-based data-quality classification based on source type and completeness (**not a calibrated statistical probability**; never described as "85% accurate"):
```python
# Barcode scan (externally_reported)
confidence_level = "high" if missing_nutrients <= 2 else "medium"

# Image scan (ai_extracted)
confidence_level = "high" if ai_confidence >= 0.85 else "medium" if ai_confidence >= 0.65 else "low"
```
Returns `{scan_type, data_provenance, quality_metrics, rules_versioning, notes}`.

#### `services/comparison_service.py`
`compare_products(products)` — accepts list of product dicts with `per_100g` and `per_serving`:
- Builds `nutrients_comparison` list with `values_per_100g`, `values_per_serving`, `diff_100g`, `diff_note`
- Diff note example: `"Peanut Butter has 18.7g (+296.8%) more protein per 100g"`
- Returns simplified `products` list (name, brand, barcode, image, serving_size_g) — no nutrition data echoed back

#### `services/alternatives_service.py`
`find_better_alternatives(current_product, user_profile)`:
- Identifies alternative items meeting explicit, measurable comparison criteria (FoodLens does **not** use universal health scores or claim AI decides what is healthier)
- Screens each candidate against user allergens and dietary preferences first
- Qualifies improvements: ≥20% less sugar (if current > 5g), ≥25% less sat fat (if current > 3g), ≥25% less sodium (if current > 150mg), or +5g more protein per 100g
- Only suggests if at least one criterion met
- Reference alternatives dataset: natural almond butter, peanut butter, roasted chickpeas, popcorn, sparkling water

---

### 4.6 Tests

| File | What it tests |
|---|---|
| `test_barcode_analysis.py` | Barcode lookup, invalid barcodes, product not found, sodium g→mg conversion, nutrition adapter, serving size parsing, `run_barcode_analysis`, endpoint validation (41 tests) |
| `test_extended_features.py` | Family profiles, scan history, saved foods, comparison, allergen screening, explainability, alternatives, consumption logging, feedback (18 tests) |
| `test_food_analysis.py` | `analyze_food_for_user`, percentage calculations |
| `test_food_insights.py` | `build_food_insights` message generation |
| `test_consumption.py` | `calculate_consumption_projection` math |
| `test_converter.py` | `convert_ai_result_to_nutrition` |
| `test_validation.py` | Nutrient validation status logic |
| `test_normalizer.py` | OCR text normalization |
| `test_ingredient_normalizer.py` | Name normalization, additive code parsing |
| `test_ingredient_explanation.py` | Explanation object structure |
| `test_ingredient_reference.py` | DB reference lookup |
| `test_ingredient_intelligence.py` | Full ingredient pipeline |
| `test_models.py` | ORM model creation and field types |
| `test_parser.py` | Nutrition text parser |
| `test_table_parser.py` | Table-layout nutrition parser |
| `test_value_recovery.py` | Missing value recovery |
| `test_personal_analysis.py` | Personalized analysis with references |
| `test_nutrition_converter.py` | AI → NutritionData conversion |

Run all:
```bash
cd backend
pytest -q
# Expected: 59 passed
```

---

### 4.7 Frontend

#### `frontend/index.html`
Single-file application (≈3067 lines). Contains:
- All CSS (variables, responsive grid, component styles, animations)
- Complete HTML structure (5 major sections: onboarding, home dashboard, scanner, results, modals)
- All JavaScript (~2000 lines)

**JavaScript globals:**
```js
const API_BASE = "http://127.0.0.1:8000"
let lastScanData = null          // Last full analysis result
let localProfile = null          // Current user's profile object
let userProfilesList = []        // All profiles for active user
let activeProfileId = null       // ID of selected family member
let compareProductList = []      // Compare tray (up to 4 items)
```

**Key JS functions (every single one):**

| Function | What it does |
|---|---|
| `escapeHtml(value)` | XSS-safe string rendering |
| `num(value)` | Format number or return "—" for null |
| `nlabel(key)` | Nutrient key → human label |
| `nunit(key)` | Nutrient key → unit string |
| `showProductApp()` | Switch from onboarding to main app |
| `openScanner()` | Show scanner, hide home/results |
| `showHome()` | Show home dashboard |
| `startNewScan()` | Reset scanner and show it |
| `showSubview(viewId)` | Show one dashboard tab, hide others |
| `loadFamilyProfiles()` | Fetch all profiles, populate dropdown |
| `openFamilyModal()` | Open family management modal |
| `closeFamilyModal()` | Close it |
| `deleteFamilyProfile(id)` | Delete profile with confirm dialog |
| `loadHomeDashboard()` | Load profile overview and welcome card |
| `setScanMethod(method)` | Toggle barcode/upload panel |
| `startBarcodeScanner()` | Init BarcodeDetector + camera stream |
| `scanBarcodeFrame()` | requestAnimationFrame detection loop |
| `stopBarcodeScanner()` | Kill camera stream |
| `lookupBarcode(barcode)` | GET /api/scans/barcode/{barcode} |
| `showBarcodeProduct(data)` | Render product preview card |
| `analyzeBarcodeProduct()` | POST /api/scans/barcode/{barcode}/analyze |
| `renderFoodSummary(data)` | Hero card with product name + energy |
| `renderAssessment(data)` | Child assessment section |
| `renderReferenceChart(data)` | Progress bars for nutrient % of daily ref |
| `renderNutrition(data)` | Per-serving stat cards |
| `renderServingCompare(data)` | Serving vs whole pack table |
| `renderSimpleInsights(data)` | 4 insight cards (sodium, protein, fiber, sat fat) |
| `renderConsumption(data)` | Pack duration + daily exposure grid |
| `renderIngredients(data)` | Ingredient list with INS code badges |
| `renderEvidence(data)` | Additive evidence cards |
| `renderExtendedIntelligence(data)` | Allergen banner + provenance + why + alternatives |
| `toggleWhyAccordion()` | Expand/collapse Why section |
| `loadHistoryList()` | Fetch + render scan history |
| `replayScanHistory(scanId)` | Load + replay full stored analysis |
| `deleteHistoryRecord(scanId)` | DELETE scan from history |
| `loadSavedFoodsList()` | Fetch + render saved foods |
| `deleteSavedFood(id)` | DELETE saved food |
| `addToCompare(id,name,brand,barcode,nutrition)` | Add to compare tray |
| `updateCompareTray()` | Show/hide compare tray banner |
| `goToCompare()` | Navigate to comparison tab |
| `clearComparisonTray()` | Empty tray + refresh UI |
| `removeFromCompare(idx)` | Remove one item from tray |
| `renderComparisonScreen()` | POST /api/products/compare + render table |
| `showToast(msg, type)` | Non-blocking bottom notification |
| `showConfirm(message, onConfirm)` | Non-blocking confirm dialog (replaces window.confirm) |

---

## 5. Architecture & Data Flow

```
USER
  │
  ├─── BARCODE SCAN ────────────────────────────────────────────────────┐
  │    (Camera or manual)                                               │
  │         │                                                           │
  │    GET /api/scans/barcode/{barcode}                                │
  │         │                                                           │
  │    product_lookup_service.py                                        │
  │         ↓                                                           │
  │    Open Food Facts API                                              │
  │         ↓                                                           │
  │    product_nutrition_normalizer.py                                  │
  │    (g sodium → mg sodium, field mapping)                           │
  │         ↓                                                           │
  │    barcode_analysis_service.py                                      │
  │    (flat nutrition → NutritionData schema)                         │
  │         │                                                           │
  └─── IMAGE UPLOAD ────────────────────────────────────────────────────┤
       (JPG/PNG/WEBP)                                                   │
            │                                                           │
       image_service.py (preprocess)                                    │
            ↓                                                           │
       nutrition_ai_extractor.py (Groq vision)                         │
            ↓                                                           │
       nutrition_converter.py                                           │
       (AI result → NutritionData)                                     │
            │                                                           │
            └───────────────────────────────────────────────────────────┘
                                    │
                            NutritionData object
                                    │
                    ┌───────────────┼────────────────────┐
                    ▼               ▼                    ▼
         nutrition_validation   nutrient_reference   ingredient_intelligence
         _service.py            _service.py          _service.py / 
         (math check)           (ICMR-NIN DB lookup) barcode text pipeline
                    │               │
                    └───────┬───────┘
                            ▼
                   food_analysis_service.py
                   (% of daily reference)
                            │
                            ▼
                   consumption_service.py
                   (daily/total projection)
                            │
                            ▼
                   food_insight_service.py
                   (human-readable insights)
                            │
                            ▼
                   child_food_assessment_service.py
                   (WHO SEAR screening if age < 18)
                            │
                            ▼
                   allergen_service.py
                   explainability_service.py
                   confidence_service.py
                   alternatives_service.py
                            │
                            ▼
                   ScanHistory (auto-saved to DB)
                            │
                            ▼
                   Unified JSON Response
                            │
                            ▼
                   frontend/index.html
                   (10 render functions)
```

---

## 6. All API Endpoints

### Users & Profiles
| Method | Path | Description |
|---|---|---|
| `POST` | `/api/users/` | Create user + auto primary profile |
| `GET` | `/api/users/{user_id}` | Get user + primary profile |
| `GET` | `/api/users/{user_id}/nutrient-references` | Personalized daily references |
| `POST` | `/api/users/{user_id}/profiles` | Add family member |
| `GET` | `/api/users/{user_id}/profiles` | List all profiles |
| `GET` | `/api/users/{user_id}/profiles/{profile_id}` | Get specific profile |
| `PUT` | `/api/users/{user_id}/profiles/{profile_id}` | Update profile |
| `DELETE` | `/api/users/{user_id}/profiles/{profile_id}` | Delete (primary protected) |

### Scans
| Method | Path | Description |
|---|---|---|
| `GET` | `/api/scans/barcode/{barcode}` | Product lookup + normalized nutrition |
| `POST` | `/api/scans/barcode/{barcode}/analyze` | Full barcode analysis pipeline |
| `POST` | `/api/scans/upload` | Image label analysis pipeline |
| `GET` | `/api/scans/history/{user_id}` | Paginated history (search, type filter) |
| `GET` | `/api/scans/history/{user_id}/{scan_id}` | Full stored analysis |
| `DELETE` | `/api/scans/history/{user_id}/{scan_id}` | Delete history record |

### Products
| Method | Path | Description |
|---|---|---|
| `POST` | `/api/products/compare` | Compare 2-4 products |
| `GET` | `/api/products/{barcode}/alternatives` | Better alternatives |

### Saved Foods
| Method | Path | Description |
|---|---|---|
| `POST` | `/api/saved-foods/` | Save to favorites |
| `GET` | `/api/saved-foods/{user_id}` | List favorites |
| `DELETE` | `/api/saved-foods/{user_id}/{saved_food_id}` | Remove favorite |

### Consumption
| Method | Path | Description |
|---|---|---|
| `POST` | `/api/consumption/` | Log intake |
| `GET` | `/api/consumption/{user_id}` | History + today's totals |
| `DELETE` | `/api/consumption/{user_id}/{record_id}` | Delete record |

### Feedback
| Method | Path | Description |
|---|---|---|
| `POST` | `/api/feedback/` | Submit correction |

---

## 7. Barcode Workflow (End-to-End)

```
1. User scans barcode (camera) OR types it manually
         ↓
2. Frontend: GET /api/scans/barcode/{barcode}
         ↓
3. routes/scans.py → product_lookup_service.lookup_product_by_barcode()
         ↓
4. HTTP GET → https://world.openfoodfacts.org/api/v3/product/{barcode}
         ↓
5. product_nutrition_normalizer.normalize_product_nutrition(nutriments)
   - Maps OFacts field names → FoodLens field names
   - Converts sodium: 0.043g → 43.0mg
   - Preserves None for missing nutrients
         ↓
6. Frontend renders product preview (brand, image, 7 key nutrients)
         ↓
7. User clicks "Analyze with FoodLens"
         ↓
8. Frontend: POST /api/scans/barcode/{barcode}/analyze
   ?user_id=1&packs_purchased=1&servings_per_day=1
         ↓
9. Validate: barcode format, user exists, inputs > 0
         ↓
10. Resolve active profile (profile_id param or primary profile)
         ↓
11. barcode_analysis_service.run_barcode_analysis()
    a. lookup_product_by_barcode() (second call for analysis)
    b. build_nutrition_from_product() → NutritionData
       - Parse serving size from "15 g" string
       - Derive servings_per_pack = 400g / 15g = 26.67
       - Scale per_100g → per_serving for each nutrient
    c. validate_nutrition_data()
    d. get_user_references()
    e. analyze_food_for_user()
    f. calculate_consumption_projection()
    g. build_food_insights()
    h. analyze_ingredients_from_text() (no AI needed — text already available)
    i. assess_child_food()
         ↓
12. Post-processing in route:
    - check_allergens_and_preferences()
    - build_why_explanations()
    - build_confidence_and_provenance()
    - find_better_alternatives()
         ↓
13. Auto-save to ScanHistory
         ↓
14. Return unified JSON
         ↓
15. Frontend: 10 render functions display the complete result
```

---

## 8. Image Label Workflow (End-to-End)

```
1. User uploads food label image (JPG/PNG/WEBP)
         ↓
2. POST /api/scans/upload?user_id=1&packs_purchased=1&servings_per_day=1
         ↓
3. Validate image extension (.jpg/.jpeg/.png/.webp)
         ↓
4. Save original to uploads/{uuid}.{ext}
         ↓
5. image_service.process_food_image() → preprocessed PNG in uploads/processed/
         ↓
6. nutrition_ai_extractor.extract_nutrition_from_image()
   → Groq multimodal LLM reads label, returns structured JSON
         ↓
7. nutrition_converter.convert_ai_result_to_nutrition() → NutritionData
         ↓
8–15. Same pipeline as barcode steps 11c–15 above
```

---

## 9. Nutrition Normalization Logic

### Sodium Unit Conversion
Open Food Facts reports sodium in **grams per 100g**. FoodLens uses **milligrams**:
```
sodium_mg = round(sodium_g × 1000, 2)
Example: 0.043 g → 43.0 mg
```

### Missing Values
Nutrients not present in source data stay `None`. They are **never coerced to 0**.
This matters for fiber, trans fat, added sugar — which are often absent from product databases.

### Serving Size Scaling & Handling Missing Servings
```
nutrient_per_serving = round(nutrient_per_100g × (serving_size_g / 100), 4)
```

**Handling Missing Serving Size:**
If no serving size is available from the package or external database:
- `serving_size_g = null`
- `per_serving = unavailable` (all nutrient fields remain `None`)
- **No 100g mirroring:** FoodLens explicitly avoids treating 100 g as a serving proxy because **100 g ≠ one serving**. A consumer-facing nutrition application must avoid that ambiguity.
- Downstream screening that operates per 100 g (such as WHO child profiling or product comparison) uses `per_100g` directly.

### Field Mapping (Open Food Facts → FoodLens)
| OFacts key | FoodLens key |
|---|---|
| `energy-kcal_100g` | `energy_kcal` |
| `proteins_100g` | `protein_g` |
| `carbohydrates_100g` | `carbohydrates_g` |
| `sugars_100g` | `total_sugar_g` |
| `added-sugars_100g` | `added_sugar_g` |
| `fat_100g` | `fat_g` |
| `saturated-fat_100g` | `saturated_fat_g` |
| `trans-fat_100g` | `trans_fat_g` |
| `fiber_100g` | `fiber_g` |
| `sodium_100g` (g) | `sodium_mg` (mg) |

---

## 10. Personalization Engine

### How it works
1. User created with `age`, `sex`, `weight_kg`.
2. `get_user_references(db, age, sex, weight_kg)` queries `NutrientReference` table by age range and sex.
3. Protein is **weight-based**: `protein_target = weight_kg × reference_value_per_kg`
4. `analyze_food_for_user(nutrition, references)` computes:
   ```
   percentage = (per_serving_value / daily_reference) × 100
   ```
5. Result shows: `{food_amount, food_unit, daily_reference, percentage}` for protein, fiber, sodium.

### Why family profiles matter
When a child profile is active, the child's age/weight/sex is used to look up **child-specific** daily references — so sodium 43mg is compared to a child's lower daily limit, not an adult's.

---

## 11. Ingredient Intelligence Pipeline

### For image scans
```
AI extraction (Groq) → normalize_ingredients() → get_additive_references() → build_ingredient_explanations()
```

### For barcode scans
```
Split ingredient text string → parse INS codes inline → normalize_ingredients() → get_additive_references() → build_ingredient_explanations()
```

### INS Code Detection
```python
# Detects: "emulsifier (INS 322)", "INS-322", "ins322"
code_match = re.search(r"\bINS[\s\-]*(\d+)\b", name, re.IGNORECASE)
```

---

## 12. Child Food Assessment (WHO SEAR)

Source: WHO South-East Asia Region Nutrient Profile Model (2017), used by FoodLens as a screening framework.

> **Citation & Context**: The official publication is the *WHO Nutrient Profile Model for South-East Asia Region* (2017), developed to assess food marketing to children. FoodLens adopts these published regional thresholds as a screening framework. (Do not cite as "2023" unless referencing a separate specific WHO revision).

**Only runs if `user_age < 18`.**

| Nutrient | Threshold (per 100g) |
|---|---|
| Saturated fat | ≥ 3.5 g |
| Total sugar | ≥ 9.0 g |
| Sodium | ≥ 350 mg |

**Status logic:**
- 0 flags → `no_major_flags`
- 1 flag → `limit`
- 2+ flags → `high_concern`

**Disclaimer**: These are public health screening thresholds, not medical safety limits.

---

## 13. Allergen & Dietary Screening

**Allergen groups** (with keyword expansion):
- `milk` → milk, dairy, whey, casein, butter, cream, cheese, lactose, etc.
- `peanuts` → peanut, arachis, groundnut
- `tree_nuts` → almond, walnut, cashew, hazelnut, pistachio, pecan, macadamia, etc.
- `soy` → soy, soya, soybean, edamame, tofu, tempeh, miso
- `gluten` → wheat, gluten, barley, rye, spelt, semolina, flour, malt
- `eggs` → egg, albumen, egg yolk, ovalbumin, mayonnaise
- `fish` → fish, salmon, tuna, cod, anchovy, sardine, etc.
- `shellfish` → shrimp, prawn, crab, lobster, oyster, mussel, scallop, krill
- `sesame` → sesame, tahini, til

**Safety rule**: If `ingredients_text` is empty/null → returns `status: "incomplete"` with explicit disclaimer. Never returns "clear" on missing data.

---

## 14. Explainability System ("Why?")

Every highlighted nutrient, flag, and additive comes with a structured "why" object:

```json
{
  "reason_type": "nutrient_reference",
  "title": "Sodium Contribution",
  "nutrient": "sodium",
  "product_value": 6.45,
  "unit": "mg",
  "reference_value": 2000,
  "percentage": 0.32,
  "explanation": "One serving contributes 6.45 mg sodium, representing 0.32% of your configured daily reference.",
  "source": "ICMR-NIN / WHO Dietary Reference"
}
```

Goal-aware: if user goal is `lower_sodium` and sodium ≥ 10% of daily ref, appends additional context.

---

## 15. Confidence & Provenance

FoodLens outputs transparent data-quality, provenance, and completeness metadata with every scan.

### Metadata Schema
```json
{
  "scan_type": "barcode",
  "data_provenance": {
    "nutrition_data": "externally_reported",
    "source_name": "Open Food Facts",
    "nutrient_references": "source_verified",
    "reference_authority": "ICMR-NIN (2020)",
    "child_screening_model": "source_verified",
    "child_model_authority": "WHO South-East Asia Region (2017)",
    "ingredient_evidence": "source_verified",
    "consumption_projection": "calculated"
  },
  "quality_metrics": {
    "confidence_level": "high",
    "missing_nutrients": ["trans_fat_g", "fiber_g"],
    "missing_nutrients_count": 2,
    "data_completeness": "partial"
  },
  "rules_versioning": {
    "who_child_profile": "WHO Nutrient Profile Model for the South-East Asia Region (2017)",
    "icmr_rda_profile": "ICMR-National Institute of Nutrition RDA Guidelines (2020)",
    "foodlens_engine": "1.2.0"
  }
}
```

### Critical Distinction: Rule-Based Classification vs. Calibrated Probability
The `confidence_level` (`"high"`, `"medium"`, `"low"`) is a **rule-based data-quality classification**, NOT a calibrated statistical probability:
- **Barcode scans**:
  - `high` if ≤ 2 missing nutrients among the 8 core tracked nutrients
  - `medium` if > 2 missing nutrients
- **Image scans**:
  - `high` if AI extraction confidence ≥ 0.85
  - `medium` if AI extraction confidence ≥ 0.65
  - `low` otherwise

> [!IMPORTANT]
> **Never call it "85% accurate" or "85% probability of correctness."**
> It is not a calibrated statistical confidence score. It indicates source type and data completeness so consumers and developers know how complete the underlying information is.

### External Data Provider Limitation (Open Food Facts)
- FoodLens uses Open Food Facts for barcode product lookups.
- The official Open Food Facts API is currently **v3** (actively evolving and recommended for new integrations).
- **Architecture isolation**: All provider communication is isolated strictly in `backend/services/product_lookup_service.py`. Core domain models and analysis routines never depend directly on the external schema.
- **Provider status**: Open Food Facts is an **external data provider, not ground truth**. FoodLens marks this data as `"externally_reported"`, preserves provenance, and allows users to submit correction reports via the feedback system (`/api/feedback`).

---

## 16. Product Comparison Feature

### How to use (frontend)
1. Analyze a food → click **⇄ Add to Compare** on result page
2. OR look up a barcode → click **⇄ Compare** on the preview card
3. OR click **+ Compare** on any Scan History or Saved Foods item
4. Up to **4 products** in the tray at once
5. Compare tray banner shows queued names with "View Comparison" shortcut
6. Go to **Compare Foods** dashboard tab to see full table

### API: POST /api/products/compare
```json
{
  "products": [
    {
      "name": "Nutella",
      "brand": "Ferrero",
      "per_100g": {"energy_kcal": 539, "protein_g": 6.3, ...},
      "per_serving": {}
    },
    {
      "name": "Peanut Butter",
      "brand": "Test",
      "per_100g": {"energy_kcal": 588, "protein_g": 25.0, ...},
      "per_serving": {}
    }
  ]
}
```

### Response: `nutrients_comparison` array
Each row: `{key, label, unit, values_per_100g: [...], diff_100g, diff_note}`

Example `diff_note`: `"Peanut Butter has 18.7g (+296.8%) more protein per 100g"`

### Best badge logic (frontend)
- **Lower-is-better** (sugar, sodium, saturated fat, trans fat, fat) → green "Best" on minimum
- **Higher-is-better** (protein, fiber) → green "Best" on maximum

---

## 17. Alternatives Engine (Explicit Comparison Criteria)

### Why FoodLens Avoids Universal "Health Scores"
FoodLens **does not assign a universal health score** to any food product, nor does it make vague marketing claims that "AI tells you which food is healthier." 

Instead, FoodLens identifies alternatives that satisfy **explicit, measurable comparison criteria** relative to the product being analyzed:
- **Sugar reduction**: ≥20% less `total_sugar_g` per 100g (evaluated when current product > 5g)
- **Saturated fat reduction**: ≥25% less `saturated_fat_g` per 100g (evaluated when current product > 3g)
- **Sodium reduction**: ≥25% less `sodium_mg` per 100g (evaluated when current product > 150mg)
- **Protein increase**: ≥5g more `protein_g` per 100g

### Strict Allergen & Dietary Screening
Candidate alternatives are screened against the active profile's configured allergens and dietary preferences (e.g. vegetarian, vegan) before consideration. Any allergen match or dietary conflict immediately excludes the candidate.

### Output Transparency
Each suggested alternative returns:
- `reasons`: Array of human-readable comparison statements (e.g. `"45% less sugar per 100 g (4.4g vs 8.0g)"`)
- `supporting_criteria`: Raw numeric differentials (`sugar_diff_g`, `sodium_diff_mg`, `sat_fat_diff_g`)
- `criteria_framework`: Explicit statement that selection is based on comparative criteria rather than arbitrary scores
- `disclaimer`: Explicit statement that suggestions are for comparative screening, not medical advice

**Curated category reference alternatives** (in `alternatives_service.py`):
- Natural Almond Butter, Natural Peanut Butter (Unsweetened), Roasted Chickpeas (Lightly Salted), Air-Popped Salted Popcorn, Sparkling Water with Lemon Essence

---

## 18. Family Profiles

- Each user can have **unlimited family member profiles**.
- One profile is always `is_primary = True` — cannot be deleted.
- `profile_type` auto-set: `"child"` if `age < 18`.
- Profiles store `allergens: JSON[]` and `dietary_preferences: JSON[]`.
- When `profile_id` is passed to any analysis endpoint, the profile's `age/sex/weight_kg/goal/allergens/dietary_preferences` are used instead of the main user's.
- **ProfileUserProxy** pattern: an in-route class is created to pass profile attributes to services that expect a user-like object, without modifying the actual User ORM model.

---

## 19. Scan History

- Every scan (barcode or image) is **automatically saved** to `ScanHistory` after analysis.
- Stores full `analysis_result` JSON — replay shows the exact original result.
- `GET /api/scans/history/{user_id}` supports:
  - Pagination (`page`, `limit`)
  - Text search across `product_name`, `brand`, `barcode`
  - Filter by `scan_type` = `"barcode"` or `"image"`
- `created_at` indexed for efficient newest-first ordering.

---

## 20. Saved Foods & Favorites

- `POST /api/saved-foods/` prevents duplicates via `(user_id, product_name)` check (+ barcode if present).
- Returns `{already_saved: true}` — frontend shows toast instead of error.
- `GET /api/saved-foods/{user_id}` returns `{total_saved, saved_foods: [...]}`.

---

## 21. Consumption Logging

- `POST /api/consumption/` stores serving count + estimated nutrients.
- `GET /api/consumption/{user_id}` returns records + `today_totals`:
  ```json
  {
    "energy_kcal": 160.0,
    "total_sugar_g": 17.0,
    "sodium_mg": 12.9,
    "saturated_fat_g": 3.18,
    "protein_g": 1.89,
    "servings_count": 2.0
  }
  ```
  Today is determined by comparing `consumed_at` to midnight UTC of current day.

---

## 22. Feedback & Data Correction

- Users submit corrections via `POST /api/feedback/` with:
  - `issue_type` ∈ `{incorrect_nutrition, missing_ingredients, unrecognized_allergen, bad_ocr, other}`
  - `message` (correction notes)
  - `submitted_data` (optional JSON of what they think is correct)
- Records stored in `FeedbackReport` — **never overwrites** verified product data automatically.
- Acts as an audit log for manual review.

---

## 23. Frontend Architecture

Single file (`frontend/index.html`) — no build tool, no framework.

### Sections
1. **Onboarding** (`#onboarding`) — Profile creation form
2. **Home Dashboard** (`#homeDashboard`) — Welcome card + action tiles + subviews
3. **Scanner** (`#scannerSection`) — Barcode panel + upload panel
4. **Results** (`#results`) — Full analysis display (10 sections)
5. **Family Modal** (`#familyModal`) — Add/view/delete family members
6. **Feedback Modal** (`#feedbackModal`) — Report inaccurate data

### State management
Pure JS globals. No framework state.
- `localStorage` persists: `user_id`, `user_name`, `active_profile_id`
- In-memory: `lastScanData`, `compareProductList`, `userProfilesList`

### Compare tray
- `compareProductList[]` holds up to 4 items
- `updateCompareTray()` shows/hides the `#compareTray` div using `style.display = "flex"/"none"` directly (CSS class approach doesn't work against inline styles)
- Each item: `{id, name, brand, barcode, nutrition}`
- `nutrition` must contain `per_100g` for comparison to work

### Non-blocking UI helpers
- `showToast(msg, type)` — Fixed-position bottom notification, auto-hides in 2.8s
- `showConfirm(message, onConfirm)` — Custom modal replaces `window.confirm()`

---

## 24. Running the Project

### Backend
```bash
cd backend
pip install -r requirements.txt
python seed_data.py           # Seeds ICMR-NIN nutrient references
python seed_ingredient_data.py  # Seeds INS additive reference DB
uvicorn main:app --reload --port 8000
```
API available at: `http://127.0.0.1:8000`
Docs at: `http://127.0.0.1:8000/docs`

### Frontend
```bash
cd frontend
python -m http.server 5500
```
Open: `http://localhost:5500`

### Tests
```bash
cd backend
pytest -q
# Expected: 59 passed
```

---

## 25. Environment Variables

Set in `backend/.env`:

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Groq LLM API key for AI nutrition + ingredient extraction |

---

## 26. Seeding Reference Data

### `seed_data.py`
Seeds `NutrientReference` table with ICMR-NIN 2020 daily reference values for:
- Protein (weight-based, g/kg), Fiber (g/day), Sodium (mg/day)
- Indexed by sex × age ranges

### `seed_ingredient_data.py`
Seeds `IngredientReference` table with INS additive entries:
- `additive_code` e.g. `"INS 322"` (Lecithin)
- `official_name`, `synonym`, `functional_class`, `description`
- `authority` (FSSAI / Codex), `source_year`, `source_url`

**Must be run once after first setup** or after deleting the database.

---

## 27. Test Suite

```
59 total tests | 0 failures
```

### test_barcode_analysis.py (41 tests)
- Barcode lookup success / failure / empty product
- Invalid barcode (non-digit)
- Product not found (404 response)
- Sodium g→mg conversion: `0.043 → 43.0`
- Missing nutrients stay `None` (fiber, trans fat, added sugar)
- `build_nutrition_from_product` adapter
- Serving size parsing: `"15 g"`, `"28g"`, `"1 tsp (5g)"`
- Quantity parsing: `"400 g"`, `"1 kg"`
- Servings per pack derivation
- `run_barcode_analysis` full flow
- Endpoint validation (invalid user, bad barcode, product not found, service unavailable)
- Ingredient text parsing + INS code detection

### test_extended_features.py (18 tests)
- Family profile create + manage
- Scan history pagination + search
- Save food + prevent duplicate
- Saved food ownership check
- Consumption logging + daily totals
- Submit user feedback

---

## 28. Key Design Decisions

### 1. Single analysis pipeline for both inputs
Barcode and image label go through identical downstream services (`validate → references → analyze → consume → insights → ingredients → child_assess`). This guarantees consistent output format and avoids duplicate logic.

### 2. None, not 0 for missing nutrients
A nutrient that wasn't reported is fundamentally different from a nutrient reported as zero. Coercing to 0 would corrupt personalized analysis percentages and child screening results.

### 3. ProfileUserProxy pattern
Rather than changing service function signatures to accept either a `User` or `Profile`, a lightweight proxy class is created inline in the route to satisfy the `user.age` / `user.sex` / `user.weight_kg` interface. Zero service-layer changes needed.

### 4. `ScanHistory` stores the full result snapshot
Analysis is expensive (external API + AI). Storing the full `analysis_result` JSON means replaying a past scan is instant — no re-analysis needed.

### 5. No "healthiness score" and explicit alternatives criteria
FoodLens never assigns a universal health score to any product. Calling something "healthy" or "unhealthy" is a medical judgment FoodLens explicitly avoids. When identifying alternatives, FoodLens does not claim "AI tells you which food is healthier." Instead, it transparently identifies alternatives that satisfy explicit user-selected or product-comparison criteria (≥20% less sugar, ≥25% less saturated fat, ≥25% less sodium, or ≥5g more protein per 100g) while strictly filtering out configured allergens and dietary conflicts.

### 6. Open Food Facts as external data provider, not ground truth
FoodLens uses Open Food Facts for barcode lookups (using the actively evolving official API v3). Open Food Facts is an external, community-maintained data provider, not ground truth. FoodLens architecturally isolates the provider within `product_lookup_service.py` to decouple core domain logic from external schema shifts, labels source data as `"externally_reported"` in provenance metadata, and allows users to report corrections via the feedback system.

### 7. Frontend as single file
No build toolchain required. Runs from `python -m http.server`. Makes the project portable and easy to demo.

### 8. Serving size: null and unavailable when missing (no 100g proxying)
When a product does not specify serving size, FoodLens sets `serving_size_g = null` and leaves `per_serving = unavailable` (all fields None). FoodLens explicitly avoids making 100 g behave like a serving proxy because **100 g ≠ one serving**, eliminating ambiguity in consumer-facing nutrition displays.

---

## 29. Interview Quick-Reference

### What does FoodLens do?
It's a food intelligence platform that takes a barcode scan or food label photo and produces personalized nutrition analysis — comparing the food to the user's daily references, projecting consumption impact, screening ingredients and allergens, and explaining every finding.

### Tech stack in one sentence
FastAPI + SQLite/SQLAlchemy backend with Groq AI for vision extraction, Open Food Facts for barcode data, and a single-file Vanilla JS frontend.

### How does the barcode flow work?
Camera/manual → GET barcode lookup → Open Food Facts → normalize nutrition (g→mg sodium) → user clicks analyze → POST analyze → build NutritionData → run same pipeline as image scan → return unified result.

### How is personalization done?
User's age/sex/weight are used to query ICMR-NIN daily reference values from the database. Protein is weight-based (g/kg). Nutrient percentages are computed per user, not generic RDAs.

### How does child assessment work?
WHO South-East Asia Region Nutrient Profile Model (2017), used by FoodLens as a screening framework (not a medical safety limit). If the child's profile is active (age < 18) and any of saturated fat ≥ 3.5g, sugar ≥ 9g, or sodium ≥ 350mg per 100g, flags are raised (2+ flags = high concern). The official WHO SEAR publication is 2017 (for assessing food marketing to children).

### How does FoodLens recommend alternatives?
"FoodLens doesn't assign a universal health score. It identifies alternatives that satisfy explicit user-selected or product-comparison criteria (such as ≥20% less sugar, ≥25% less saturated fat, ≥25% less sodium, or +5g more protein per 100g) filtered against the user's allergens and dietary preferences." Never claim "AI tells you which food is healthier."

### How is confidence calculated and what does it mean?
"It's a rule-based confidence/provenance indicator based on source type and completeness; it is not a calibrated probability."
- Barcode (externally_reported): high if ≤ 2 missing nutrients, medium otherwise
- Image (ai_extracted): high if AI confidence ≥ 0.85, medium if ≥ 0.65, low otherwise
Never describe it as "85% accurate" or "85% probability of correctness."

### What is the external-data limitation with Open Food Facts?
"Open Food Facts is an external data provider, not ground truth. FoodLens isolates the external v3 integration in product_lookup_service.py, preserves provenance in metadata, and allows users to report incorrect information."

### How does FoodLens handle missing serving sizes?
When no serving size is available, `serving_size_g = null` and `per_serving = unavailable`. FoodLens avoids making 100 g behave like a serving because 100 g ≠ one serving, and a consumer-facing nutrition app should avoid that ambiguity.

### How are ingredients analyzed for barcodes?
No AI needed — the ingredient text from Open Food Facts is split on commas/semicolons, INS codes detected via regex, then normalized and looked up in the local additive reference database.

### What is ProfileUserProxy?
An inline class in the route that wraps a `Profile` object to match the `user.age`/`user.weight_kg` interface expected by services — so we don't change service signatures when a family member's profile is active.

### Why store full analysis in ScanHistory?
Analysis is expensive (external API calls, AI). Storing the JSON means replaying history is O(1) — just read the stored JSON. No re-analysis.

### How does comparison work?
Frontend queues up to 4 products in `compareProductList[]`. On view, it POSTs all to `/api/products/compare` with `per_100g` dicts. Backend computes per-nutrient differences and diff notes. Frontend renders "Best" badges based on min/max of each row.

### Why use `display: "flex"/"none"` directly for the compare tray?
Inline `style="display:none"` has higher CSS specificity than a class. Using `classList.add("visible")` can't override it. Direct `element.style.display` always works.
