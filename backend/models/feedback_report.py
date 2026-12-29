from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Text
from datetime import datetime
from database import Base

class FeedbackReport(Base):
    __tablename__ = 'feedback_reports'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'), nullable=True, index=True)
    scan_id = Column(Integer, ForeignKey('scan_history.id', ondelete='SET NULL'), nullable=True)
    barcode = Column(String, nullable=True, index=True)

    issue_type = Column(String, nullable=False) # e.g. 'incorrect_nutrition', 'incorrect_ingredients', 'incorrect_barcode', 'wrong_serving_size', 'other'
    message = Column(Text, nullable=False)
    submitted_data = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
