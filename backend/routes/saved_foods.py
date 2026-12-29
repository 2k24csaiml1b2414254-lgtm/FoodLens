from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, Any
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.saved_food import SavedFood

router = APIRouter(
    prefix="/api/saved-foods",
    tags=["Saved Foods"]
)


class SaveFoodRequest(BaseModel):
    user_id: int
    scan_id: Optional[int] = None
    product_name: str = Field(min_length=1)
    brand: Optional[str] = None
    barcode: Optional[str] = None
    image_url: Optional[str] = None
    nutrition_summary: Optional[dict[str, Any]] = None
    source: Optional[str] = None


@router.post("/", status_code=status.HTTP_201_CREATED)
def save_food(
    payload: SaveFoodRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == payload.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Prevent accidental duplicates
    existing_query = db.query(SavedFood).filter(
        SavedFood.user_id == payload.user_id,
        SavedFood.product_name == payload.product_name
    )
    if payload.barcode:
        existing_query = existing_query.filter(SavedFood.barcode == payload.barcode)

    existing = existing_query.first()
    if existing:
        return {
            "message": "Product is already in your saved foods",
            "saved_food_id": existing.id,
            "already_saved": True
        }

    saved = SavedFood(
        user_id=payload.user_id,
        scan_id=payload.scan_id,
        product_name=payload.product_name,
        brand=payload.brand,
        barcode=payload.barcode,
        image_url=payload.image_url,
        nutrition_summary=payload.nutrition_summary,
        source=payload.source
    )
    db.add(saved)
    db.commit()
    db.refresh(saved)

    return {
        "message": "Food saved to favorites",
        "saved_food_id": saved.id,
        "already_saved": False
    }


@router.get("/{user_id}")
def get_user_saved_foods(
    user_id: int,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    items = (
        db.query(SavedFood)
        .filter(SavedFood.user_id == user_id)
        .order_by(SavedFood.created_at.desc())
        .all()
    )

    return {
        "user_id": user_id,
        "total_saved": len(items),
        "saved_foods": [
            {
                "id": item.id,
                "scan_id": item.scan_id,
                "product_name": item.product_name,
                "brand": item.brand,
                "barcode": item.barcode,
                "image_url": item.image_url,
                "nutrition_summary": item.nutrition_summary,
                "source": item.source,
                "created_at": item.created_at.isoformat() if item.created_at else None
            }
            for item in items
        ]
    }


@router.delete("/{user_id}/{saved_food_id}")
def remove_saved_food(
    user_id: int,
    saved_food_id: int,
    db: Session = Depends(get_db)
):
    item = (
        db.query(SavedFood)
        .filter(SavedFood.id == saved_food_id, SavedFood.user_id == user_id)
        .first()
    )
    if not item:
        raise HTTPException(
            status_code=404,
            detail="Saved food not found or does not belong to this user"
        )

    db.delete(item)
    db.commit()

    return {
        "message": "Saved food removed successfully",
        "deleted_id": saved_food_id
    }
