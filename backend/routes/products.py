from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, Any
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.profile import Profile
from models.scan_history import ScanHistory
from services.comparison_service import compare_products
from services.alternatives_service import find_better_alternatives
from services.product_lookup_service import lookup_product_by_barcode

router = APIRouter(
    prefix="/api/products",
    tags=["Products"]
)


class CompareRequest(BaseModel):
    user_id: Optional[int] = None
    scan_ids: Optional[list[int]] = None
    barcodes: Optional[list[str]] = None
    products: Optional[list[dict[str, Any]]] = None


@router.post("/compare")
def compare_food_products(
    payload: CompareRequest,
    db: Session = Depends(get_db)
):
    """
    Compare 2 or more products side-by-side using the same normalized nutrition schema.
    Can resolve products via scan_ids, barcodes, or directly provided product objects.
    """
    resolved_products: list[dict[str, Any]] = []

    # 1. From scan_ids
    if payload.scan_ids:
        for s_id in payload.scan_ids:
            query = db.query(ScanHistory).filter(ScanHistory.id == s_id)
            if payload.user_id:
                query = query.filter(ScanHistory.user_id == payload.user_id)
            scan = query.first()
            if scan:
                nutr = scan.nutrition_data or {}
                resolved_products.append({
                    "name": scan.product_name or "Scanned Food",
                    "brand": scan.brand or "",
                    "barcode": scan.barcode,
                    "image": scan.image_url,
                    "serving_size_g": scan.serving_size_g,
                    "servings_per_pack": scan.servings_per_pack,
                    "per_100g": nutr.get("per_100g", {}),
                    "per_serving": nutr.get("per_serving", {})
                })

    # 2. From barcodes
    if payload.barcodes:
        for b in payload.barcodes:
            lookup = lookup_product_by_barcode(b)
            if lookup.get("found"):
                prod = lookup["product"]
                nutr = prod.get("nutrition") or {}
                resolved_products.append({
                    "name": prod.get("name") or "Product",
                    "brand": prod.get("brand") or "",
                    "barcode": b,
                    "image": prod.get("image") or prod.get("image_small"),
                    "serving_size_g": None,
                    "servings_per_pack": None,
                    "per_100g": nutr,
                    "per_serving": None
                })

    # 3. Directly provided products
    if payload.products:
        resolved_products.extend(payload.products)

    if len(resolved_products) < 2:
        raise HTTPException(
            status_code=400,
            detail="At least 2 valid products are required for comparison."
        )

    return compare_products(resolved_products)


@router.get("/{barcode}/alternatives")
def get_product_alternatives(
    barcode: str,
    user_id: Optional[int] = Query(None),
    profile_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Get better alternatives for a product based on explicit nutritional criteria,
    respecting user dietary preferences, goals, and allergens.
    """
    lookup = lookup_product_by_barcode(barcode)
    if not lookup.get("found"):
        raise HTTPException(
            status_code=404,
            detail="Product not found in database to evaluate alternatives."
        )

    product = lookup["product"]

    user_profile_data: dict[str, Any] = {}
    if profile_id:
        p = db.query(Profile).filter(Profile.id == profile_id).first()
        if p:
            user_profile_data = {
                "goal": p.goal,
                "dietary_preferences": p.dietary_preferences or [],
                "allergens": p.allergens or []
            }
    elif user_id:
        u = db.query(User).filter(User.id == user_id).first()
        if u:
            primary_p = db.query(Profile).filter(Profile.user_id == u.id, Profile.is_primary == True).first()
            user_profile_data = {
                "goal": u.goal,
                "dietary_preferences": primary_p.dietary_preferences if primary_p else [],
                "allergens": primary_p.allergens if primary_p else []
            }

    alternatives = find_better_alternatives(product, user_profile_data)

    return {
        "barcode": barcode,
        "product_name": product.get("name"),
        "brand": product.get("brand"),
        "total_alternatives": len(alternatives),
        "alternatives": alternatives
    }
