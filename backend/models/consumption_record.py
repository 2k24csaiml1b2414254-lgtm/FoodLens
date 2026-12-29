from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from datetime import datetime
from database import Base

class ConsumptionRecord(Base):
    __tablename__ = 'consumption_records'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), index=True, nullable=False)
    profile_id = Column(Integer, ForeignKey('profiles.id', ondelete='SET NULL'), nullable=True, index=True)

    product_name = Column(String, nullable=False)
    brand = Column(String, nullable=True)
    barcode = Column(String, nullable=True)
    servings_consumed = Column(Float, default=1.0, nullable=False)

    estimated_nutrients = Column(JSON, nullable=True) # energy_kcal, total_sugar_g, sodium_mg, saturated_fat_g, protein_g
    source = Column(String, default='manual_estimate')
    consumed_at = Column(DateTime, default=datetime.utcnow, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
