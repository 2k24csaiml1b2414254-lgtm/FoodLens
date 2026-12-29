from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends,
    Query
)
from typing import Optional, Any
from sqlalchemy.orm import Session
from pathlib import Path
import uuid
import re
from datetime import datetime, timezone

from database import get_db
from models.user import User
from models.profile import Profile
from models.scan_history import ScanHistory

from services.product_lookup_service import lookup_product_by_barcode
from services.barcode_analysis_service import run_barcode_analysis
from services.child_food_assessment_service import assess_child_food
from services.ingredient_intelligence_service import analyze_ingredients
from services.ocr_service import extract_text
from services.ocr_normalizer import normalize_ocr_text
from services.nutrition_ai_extractor import extract_nutrition_from_image
from services.nutrition_converter import convert_ai_result_to_nutrition
from services.consumption_service import calculate_consumption_projection
from services.food_insight_service import build_food_insights
from services.nutrition_table_parser import parse_nutrition_rows
from services.nutrition_value_recovery import recover_value_using_serving_size
from services.image_service import process_food_image
from services.nutrient_reference_service import get_user_references
from services.food_analysis_service import analyze_food_for_user
from services.nutrition_validation_service import validate_nutrition_data

from services.allergen_service import check_allergens_and_preferences
from services.explainability_service import build_why_explanations
from services.confidence_service import build_confidence_and_provenance
from services.alternatives_service import find_better_alternatives

router = APIRouter(
    prefix="/api/scans",
    tags=["Food Scans"]
)


# ==========================================
# DIRECTORIES
# ==========================================

UPLOAD_DIR = Path("uploads")
PROCESSED_DIR = Path("uploads/processed")

UPLOAD_DIR.mkdir(exist_ok=True)
PROCESSED_DIR.mkdir(exist_ok=True)


# ==========================================
# ALLOWED IMAGE TYPES
# ==========================================

ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}


@router.get("/barcode/{barcode}")
def get_product_by_barcode(barcode: str):
    return lookup_product_by_barcode(barcode)


# ==========================================
# BARCODE FULL ANALYSIS
# ==========================================

@router.post("/barcode/{barcode}/analyze")
def analyze_barcode_product(
    barcode: str,
    user_id: int,
    packs_purchased: float = 1.0,
    servings_per_day: float = 1.0,
    profile_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Run the full FoodLens analysis pipeline on a barcode product.
    Reuses the same analysis pipeline as the image-label upload endpoint.
    Supports active family/child profiles.
    """

    # 1. Validate barcode format
    cleaned = barcode.strip()
    if not cleaned:
        raise HTTPException(
            status_code=400,
            detail="Barcode cannot be empty."
        )
    if not cleaned.isdigit():
        raise HTTPException(
            status_code=400,
            detail="Barcode must contain digits only."
        )

    # 2. Validate inputs
    if packs_purchased <= 0:
        raise HTTPException(
            status_code=400,
            detail="packs_purchased must be greater than 0."
        )
    if servings_per_day <= 0:
        raise HTTPException(
            status_code=400,
            detail="servings_per_day must be greater than 0."
        )

    # 3. Validate user
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found."
        )

    # Resolve active profile if specified, else primary profile
    active_profile = None
    if profile_id:
        active_profile = db.query(Profile).filter(Profile.id == profile_id, Profile.user_id == user_id).first()
    if not active_profile:
        active_profile = db.query(Profile).filter(Profile.user_id == user_id, Profile.is_primary == True).first()

    analysis_user = user
    if active_profile:
        class ProfileUserProxy:
            def __init__(self, uid, age, sex, weight_kg, goal):
                self.id = uid
                self.age = age
                self.sex = sex
                self.weight_kg = weight_kg
                self.goal = goal
        analysis_user = ProfileUserProxy(
            uid=user.id,
            age=active_profile.age,
            sex=active_profile.sex,
            weight_kg=active_profile.weight_kg,
            goal=active_profile.goal,
        )

    # 4. Run full analysis via adapter
    try:
        result = run_barcode_analysis(
            barcode=cleaned,
            user=analysis_user,
            packs_purchased=packs_purchased,
            servings_per_day=servings_per_day,
            db=db
        )
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Barcode analysis failed: {str(error)}"
        )

    # 5. Product not found or external service unavailable
    if not result.get("found"):
        message = (
            result.get("message")
            or result.get("error")
            or "Product not found in the product database."
        )
        status_code = 503 if "unavailable" in message.lower() else 404
        raise HTTPException(
            status_code=status_code,
            detail=message
        )

    # 6. Attach extended intelligence: Allergens, Explanations, Confidence, Alternatives
    product = result.get("product") or {}
    ingredients_text = product.get("ingredients")
    user_allergens = active_profile.allergens if active_profile else []
    user_dietary = active_profile.dietary_preferences if active_profile else []
    user_goal = active_profile.goal if active_profile else user.goal

    allergens_result = check_allergens_and_preferences(
        ingredients_text=ingredients_text,
        user_allergens=user_allergens,
        dietary_preferences=user_dietary
    )
    why_explanations = build_why_explanations(
        product_name=product.get("name"),
        nutrition_per_serving=result.get("nutrition", {}).get("per_serving", {}),
        personalized_analysis=result.get("personalized_analysis", {}),
        child_assessment=result.get("child_assessment"),
        user_goal=user_goal,
        allergens_result=allergens_result,
        ingredient_intelligence=result.get("ingredient_intelligence")
    )
    confidence_metadata = build_confidence_and_provenance(
        scan_type="barcode",
        product_nutrition=result.get("nutrition", {}).get("per_100g"),
        source_info=result.get("source"),
        ingredients_text=ingredients_text
    )
    better_alternatives = find_better_alternatives(
        current_product=product,
        user_profile={
            "allergens": user_allergens,
            "dietary_preferences": user_dietary,
            "goal": user_goal
        }
    )

    result["allergens_screening"] = allergens_result
    result["why_explanations"] = why_explanations
    result["confidence_metadata"] = confidence_metadata
    result["better_alternatives"] = better_alternatives
    if active_profile:
        result["profile_id"] = active_profile.id
        result["profile_name"] = active_profile.name

    # 7. Automatically record to ScanHistory
    try:
        history_record = ScanHistory(
            user_id=user.id,
            profile_id=active_profile.id if active_profile else None,
            scan_type="barcode",
            barcode=cleaned,
            product_name=product.get("name") or "Barcode Product",
            brand=product.get("brand"),
            image_url=product.get("image") or product.get("image_small"),
            serving_size_g=result.get("nutrition", {}).get("serving_size_g"),
            servings_per_pack=result.get("nutrition", {}).get("servings_per_pack"),
            nutrition_data=result.get("nutrition"),
            ingredients_text=ingredients_text,
            analysis_result=result,
            confidence_metadata=confidence_metadata,
            source=result.get("source"),
            created_at=datetime.now(timezone.utc)
        )
        db.add(history_record)
        db.commit()
        db.refresh(history_record)
        result["scan_id"] = history_record.id
    except Exception as e:
        db.rollback()
        # Non-fatal if history save has an issue
        result["scan_id"] = None

    return result


# ==========================================
# UPLOAD FOOD IMAGE
# ==========================================

@router.post("/upload")
async def upload_food_image(
    user_id: int,
    packs_purchased: float,
    servings_per_day: float,
    profile_id: Optional[int] = Query(None),
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # ==========================================
    # 1. FIND USER & ACTIVE PROFILE
    # ==========================================

    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    active_profile = None
    if profile_id:
        active_profile = db.query(Profile).filter(Profile.id == profile_id, Profile.user_id == user_id).first()
    if not active_profile:
        active_profile = db.query(Profile).filter(Profile.user_id == user_id, Profile.is_primary == True).first()

    eff_age = active_profile.age if active_profile else user.age
    eff_sex = active_profile.sex if active_profile else user.sex
    eff_weight = active_profile.weight_kg if active_profile else user.weight_kg
    eff_goal = active_profile.goal if active_profile else user.goal

    # ==========================================
    # 2. VALIDATE IMAGE
    # ==========================================

    if not image.filename:
        raise HTTPException(
            status_code=400,
            detail="No image provided"
        )

    extension = Path(image.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG, PNG and WEBP images are allowed"
        )

    # ==========================================
    # 3. CREATE UNIQUE FILENAMES
    # ==========================================

    unique_id = uuid.uuid4()
    original_filename = f"{unique_id}{extension}"
    processed_filename = f"{unique_id}_processed.png"

    original_path = UPLOAD_DIR / original_filename
    processed_path = PROCESSED_DIR / processed_filename

    # ==========================================
    # 4. SAVE ORIGINAL IMAGE
    # ==========================================

    contents = await image.read()
    with open(original_path, "wb") as file:
        file.write(contents)

    # ==========================================
    # 5. IMAGE PROCESSING
    # ==========================================

    try:
        process_food_image(
            str(original_path),
            str(processed_path)
        )
    except Exception as error:
        original_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=400,
            detail=f"Image processing failed: {str(error)}"
        )

    # ==========================================
    # 6. AI NUTRITION EXTRACTION
    # ==========================================

    try:
        ai_result = extract_nutrition_from_image(str(original_path))
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"AI nutrition extraction failed: {str(error)}"
        )

    # ==========================================
    # 7. CONVERT AI RESULT TO NUTRITION DATA
    # ==========================================

    try:
        nutrition = convert_ai_result_to_nutrition(ai_result)
    except Exception as error:
        raise HTTPException(
            status_code=422,
            detail=f"Nutrition conversion failed: {str(error)}"
        )

    # ==========================================
    # 8. VALIDATE NUTRITION
    # ==========================================

    validation = validate_nutrition_data(nutrition)

    # ==========================================
    # 9. GET USER NUTRIENT REFERENCES
    # ==========================================

    references = get_user_references(
        db=db,
        age=eff_age,
        sex=eff_sex,
        weight_kg=eff_weight
    )

    # ==========================================
    # 10. PERSONALIZED FOOD ANALYSIS
    # ==========================================

    personalized_analysis = analyze_food_for_user(
        nutrition=nutrition,
        references=references
    )

    # ==========================================
    # 11. PREPARE NUTRITION PER SERVING
    # ==========================================

    nutrition_per_serving = {
        "energy_kcal": nutrition.per_serving.energy_kcal,
        "protein_g": nutrition.per_serving.protein_g,
        "carbohydrates_g": nutrition.per_serving.carbohydrates_g,
        "total_sugar_g": nutrition.per_serving.total_sugar_g,
        "added_sugar_g": nutrition.per_serving.added_sugar_g,
        "fat_g": nutrition.per_serving.fat_g,
        "saturated_fat_g": nutrition.per_serving.saturated_fat_g,
        "trans_fat_g": nutrition.per_serving.trans_fat_g,
        "fiber_g": nutrition.per_serving.fiber_g,
        "sodium_mg": nutrition.per_serving.sodium_mg
    }

    # ==========================================
    # 12. CONSUMPTION PROJECTION
    # ==========================================

    try:
        consumption = calculate_consumption_projection(
            servings_per_pack=nutrition.servings_per_pack or 1.0,
            packs_purchased=packs_purchased,
            servings_per_day=servings_per_day,
            nutrition_per_serving=nutrition_per_serving
        )
    except Exception as error:
        raise HTTPException(
            status_code=422,
            detail=f"Consumption calculation failed: {str(error)}"
        )

    # ==========================================
    # 13. FOODLENS INSIGHTS & INGREDIENTS
    # ==========================================

    insights = build_food_insights(
        personalized_analysis=personalized_analysis,
        consumption_projection=consumption
    )
    ingredient_intelligence = analyze_ingredients(
        db=db,
        image_path=str(original_path)
    )
    child_assessment = assess_child_food(
        nutrition=nutrition,
        user_age=eff_age
    )

    # ==========================================
    # 14. EXTENDED INTELLIGENCE
    # ==========================================

    extracted_ingredients = ingredient_intelligence.get("ingredients", [])
    raw_ingredients_text = ", ".join([i.get("name", "") for i in extracted_ingredients])

    user_allergens = active_profile.allergens if active_profile else []
    user_dietary = active_profile.dietary_preferences if active_profile else []

    allergens_result = check_allergens_and_preferences(
        ingredients_text=raw_ingredients_text,
        user_allergens=user_allergens,
        dietary_preferences=user_dietary
    )
    why_explanations = build_why_explanations(
        product_name="Scanned Food Label",
        nutrition_per_serving=nutrition_per_serving,
        personalized_analysis=personalized_analysis,
        child_assessment=child_assessment,
        user_goal=eff_goal,
        allergens_result=allergens_result,
        ingredient_intelligence=ingredient_intelligence
    )
    confidence_metadata = build_confidence_and_provenance(
        scan_type="image",
        product_nutrition=nutrition.per_100g.model_dump() if nutrition.per_100g else None,
        source_info={"name": "Packaging Label Photo"},
        ingredients_text=raw_ingredients_text,
        ai_confidence=ai_result.get("confidence")
    )
    better_alternatives = find_better_alternatives(
        current_product={"per_100g": nutrition.per_100g.model_dump() if nutrition.per_100g else {}},
        user_profile={
            "allergens": user_allergens,
            "dietary_preferences": user_dietary,
            "goal": eff_goal
        }
    )

    # ==========================================
    # 15. FINAL RESPONSE
    # ==========================================

    final_result = {
        "message": "Food image analyzed successfully",
        "user_id": user.id,
        "original_image": str(original_path),
        "processed_image": str(processed_path),
        "nutrition": nutrition.model_dump(),
        "validation": validation,
        "nutrient_references": references,
        "personalized_analysis": personalized_analysis,
        "consumption_projection": consumption,
        "insights": insights,
        "ingredient_intelligence": ingredient_intelligence,
        "ai_confidence": ai_result.get("confidence"),
        "child_assessment": child_assessment,
        "needs_review": ai_result.get("needs_review", False),
        "allergens_screening": allergens_result,
        "why_explanations": why_explanations,
        "confidence_metadata": confidence_metadata,
        "better_alternatives": better_alternatives
    }

    if active_profile:
        final_result["profile_id"] = active_profile.id
        final_result["profile_name"] = active_profile.name

    # Auto-save to ScanHistory
    try:
        history_record = ScanHistory(
            user_id=user.id,
            profile_id=active_profile.id if active_profile else None,
            scan_type="image",
            barcode=None,
            product_name="Scanned Food Label",
            brand="Packaging",
            image_url=str(original_path),
            serving_size_g=nutrition.serving_size_g,
            servings_per_pack=nutrition.servings_per_pack,
            nutrition_data=nutrition.model_dump(),
            ingredients_text=raw_ingredients_text,
            analysis_result=final_result,
            confidence_metadata=confidence_metadata,
            source={"name": "Image Scan", "type": "label_image"},
            created_at=datetime.utcnow()
        )
        db.add(history_record)
        db.commit()
        db.refresh(history_record)
        final_result["scan_id"] = history_record.id
    except Exception:
        db.rollback()
        final_result["scan_id"] = None

    return final_result


# ==========================================
# SCAN HISTORY ENDPOINTS
# ==========================================

@router.get("/history/{user_id}")
def get_scan_history(
    user_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    scan_type: Optional[str] = Query(None), # 'barcode' or 'image'
    query: Optional[str] = Query(None),
    barcode: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Retrieve paginated scan history for a user, newest first.
    Supports filtering by scan_type, query (product name or brand), or barcode.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    q = db.query(ScanHistory).filter(ScanHistory.user_id == user_id)

    if scan_type:
        q = q.filter(ScanHistory.scan_type == scan_type.lower().strip())

    if barcode:
        q = q.filter(ScanHistory.barcode == barcode.strip())

    if query:
        term = f"%{query.strip().lower()}%"
        q = q.filter(
            (ScanHistory.product_name.ilike(term)) |
            (ScanHistory.brand.ilike(term)) |
            (ScanHistory.barcode.ilike(term))
        )

    total = q.count()
    offset = (page - 1) * limit
    items = q.order_by(ScanHistory.created_at.desc()).offset(offset).limit(limit).all()

    return {
        "user_id": user_id,
        "total": total,
        "page": page,
        "limit": limit,
        "scans": [
            {
                "id": s.id,
                "profile_id": s.profile_id,
                "scan_type": s.scan_type,
                "barcode": s.barcode,
                "product_name": s.product_name or "Scanned Product",
                "brand": s.brand or "",
                "image_url": s.image_url,
                "serving_size_g": s.serving_size_g,
                "servings_per_pack": s.servings_per_pack,
                "nutrition_summary": (s.nutrition_data or {}).get("per_100g") or (s.nutrition_data or {}).get("per_serving"),
                "created_at": s.created_at.isoformat() if s.created_at else None
            }
            for s in items
        ]
    }


@router.get("/history/{user_id}/{scan_id}")
def get_single_scan_history(
    user_id: int,
    scan_id: int,
    db: Session = Depends(get_db)
):
    """
    Retrieve full stored analysis result for a historical scan.
    Enforces user ownership check.
    """
    scan = (
        db.query(ScanHistory)
        .filter(ScanHistory.id == scan_id, ScanHistory.user_id == user_id)
        .first()
    )
    if not scan:
        raise HTTPException(
            status_code=404,
            detail="Scan not found or does not belong to this user"
        )

    return {
        "id": scan.id,
        "user_id": scan.user_id,
        "profile_id": scan.profile_id,
        "scan_type": scan.scan_type,
        "barcode": scan.barcode,
        "product_name": scan.product_name,
        "brand": scan.brand,
        "image_url": scan.image_url,
        "serving_size_g": scan.serving_size_g,
        "servings_per_pack": scan.servings_per_pack,
        "created_at": scan.created_at.isoformat() if scan.created_at else None,
        "analysis_result": scan.analysis_result or {}
    }


@router.delete("/history/{user_id}/{scan_id}")
def delete_scan_history_record(
    user_id: int,
    scan_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a scan from history. Enforces user ownership check.
    """
    scan = (
        db.query(ScanHistory)
        .filter(ScanHistory.id == scan_id, ScanHistory.user_id == user_id)
        .first()
    )
    if not scan:
        raise HTTPException(
            status_code=404,
            detail="Scan record not found or does not belong to this user"
        )

    db.delete(scan)
    db.commit()

    return {
        "message": "Scan deleted successfully from history",
        "deleted_id": scan_id
    }