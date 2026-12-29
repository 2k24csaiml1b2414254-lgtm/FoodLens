from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, Any
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from database import get_db
from models.feedback_report import FeedbackReport

router = APIRouter(
    prefix="/api/feedback",
    tags=["Feedback"]
)


class FeedbackSubmission(BaseModel):
    user_id: Optional[int] = None
    scan_id: Optional[int] = None
    barcode: Optional[str] = None
    issue_type: str = Field(min_length=2) # 'incorrect_nutrition', 'incorrect_ingredients', 'incorrect_barcode', 'wrong_serving_size', 'other'
    message: str = Field(min_length=5)
    submitted_data: Optional[dict[str, Any]] = None


@router.post("/", status_code=status.HTTP_201_CREATED)
def submit_feedback(
    payload: FeedbackSubmission,
    db: Session = Depends(get_db)
):
    """
    Submit user corrections or quality feedback.
    Maintained separately in audit logs; never silently overwrites verified product data.
    """
    report = FeedbackReport(
        user_id=payload.user_id,
        scan_id=payload.scan_id,
        barcode=payload.barcode,
        issue_type=payload.issue_type,
        message=payload.message,
        submitted_data=payload.submitted_data,
        created_at=datetime.utcnow()
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return {
        "message": "Thank you. Your feedback has been recorded for review.",
        "report_id": report.id
    }
