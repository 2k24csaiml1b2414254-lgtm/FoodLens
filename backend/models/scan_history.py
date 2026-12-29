from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Text
from datetime import datetime
from database import Base

class ScanHistory(Base):
    __tablename__ = 'scan_history'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), index=True, nullable=False)
    profile_id = Column(Integer, ForeignKey('profiles.id', ondelete='SET NULL'), nullable=True, index=True)

    scan_type = Column(String, nullable=False) # 'barcode' or 'image'
    barcode = Column(String, nullable=True, index=True)
    product_name = Column(String, nullable=True)
    brand = Column(String, nullable=True)
    image_url = Column(String, nullable=True)

    serving_size_g = Column(Float, nullable=True)
    servings_per_pack = Column(Float, nullable=True)

    nutrition_data = Column(JSON, nullable=True) # per_100g, per_serving
    ingredients_text = Column(Text, nullable=True)
    analysis_result = Column(JSON, nullable=True) # full analysis result payload
    confidence_metadata = Column(JSON, nullable=True)
    source = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, index=True)
