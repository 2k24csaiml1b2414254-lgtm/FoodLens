from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, UniqueConstraint
from datetime import datetime
from database import Base

class SavedFood(Base):
    __tablename__ = 'saved_foods'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), index=True, nullable=False)
    scan_id = Column(Integer, ForeignKey('scan_history.id', ondelete='SET NULL'), nullable=True)

    product_name = Column(String, nullable=False)
    brand = Column(String, nullable=True)
    barcode = Column(String, nullable=True, index=True)
    image_url = Column(String, nullable=True)
    nutrition_summary = Column(JSON, nullable=True)
    source = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('user_id', 'barcode', 'product_name', name='uq_user_saved_food'),
    )
