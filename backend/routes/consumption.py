from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional, Any
from sqlalchemy.orm import Session
from datetime import datetime, date, timezone

from database import get_db
from models.user import User
from models.consumption_record import ConsumptionRecord

router = APIRouter(
    prefix="/api/consumption",
    tags=["Consumption"]
)


class LogConsumptionRequest(BaseModel):
    user_id: int
    profile_id: Optional[int] = None
    product_name: str = Field(min_length=1)
    brand: Optional[str] = None
    barcode: Optional[str] = None
    servings_consumed: float = Field(gt=0, default=1.0)
    estimated_nutrients: Optional[dict[str, Any]] = None
    source: Optional[str] = "manual_estimate"


@router.post("/", status_code=status.HTTP_201_CREATED)
def log_consumption(
    payload: LogConsumptionRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == payload.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    record = ConsumptionRecord(
        user_id=payload.user_id,
        profile_id=payload.profile_id,
        product_name=payload.product_name,
        brand=payload.brand,
        barcode=payload.barcode,
        servings_consumed=payload.servings_consumed,
        estimated_nutrients=payload.estimated_nutrients or {},
        source=payload.source or "manual_estimate",
        consumed_at=datetime.utcnow()
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "message": "Consumption logged successfully",
        "record_id": record.id
    }


@router.get("/{user_id}")
def get_consumption_history(
    user_id: int,
    limit: int = Query(50, ge=1, le=200),
    profile_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    query = db.query(ConsumptionRecord).filter(ConsumptionRecord.user_id == user_id)
    if profile_id:
        query = query.filter(ConsumptionRecord.profile_id == profile_id)

    records = (
        query
        .order_by(ConsumptionRecord.consumed_at.desc())
        .limit(limit)
        .all()
    )

    # Calculate today's totals
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_records = [r for r in records if r.consumed_at >= today_start]

    today_totals = {
        "energy_kcal": 0.0,
        "total_sugar_g": 0.0,
        "sodium_mg": 0.0,
        "saturated_fat_g": 0.0,
        "protein_g": 0.0,
        "servings_count": 0.0
    }

    for r in today_records:
        today_totals["servings_count"] += r.servings_consumed
        nutr = r.estimated_nutrients or {}
        for k in ["energy_kcal", "total_sugar_g", "sodium_mg", "saturated_fat_g", "protein_g"]:
            val = nutr.get(k)
            if val is not None:
                try:
                    today_totals[k] += round(float(val) * r.servings_consumed, 2)
                except (ValueError, TypeError):
                    pass

    # Round totals
    for k in today_totals:
        today_totals[k] = round(today_totals[k], 2)

    return {
        "user_id": user_id,
        "total_records": len(records),
        "today_totals": today_totals,
        "records": [
            {
                "id": r.id,
                "profile_id": r.profile_id,
                "product_name": r.product_name,
                "brand": r.brand,
                "barcode": r.barcode,
                "servings_consumed": r.servings_consumed,
                "estimated_nutrients": r.estimated_nutrients,
                "consumed_at": r.consumed_at.isoformat() if r.consumed_at else None,
                "source": r.source
            }
            for r in records
        ],
        "disclaimer": "Nutrient totals are estimations calculated from reported serving nutrition multiplied by entered consumption frequency. They are informational estimates and not clinical intake records."
    }


@router.delete("/{user_id}/{record_id}")
def delete_consumption_record(
    user_id: int,
    record_id: int,
    db: Session = Depends(get_db)
):
    record = (
        db.query(ConsumptionRecord)
        .filter(ConsumptionRecord.id == record_id, ConsumptionRecord.user_id == user_id)
        .first()
    )
    if not record:
        raise HTTPException(
            status_code=404,
            detail="Consumption record not found or does not belong to this user"
        )

    db.delete(record)
    db.commit()

    return {
        "message": "Consumption record deleted successfully",
        "deleted_id": record_id
    }
