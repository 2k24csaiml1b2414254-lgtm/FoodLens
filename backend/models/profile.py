from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, JSON
from datetime import datetime
from database import Base

class Profile(Base):
    __tablename__ = 'profiles'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), index=True, nullable=False)

    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    sex = Column(String, nullable=False)

    height_cm = Column(Float, nullable=False)
    weight_kg = Column(Float, nullable=False)

    activity_level = Column(String, nullable=False)
    goal = Column(String, nullable=False)

    profile_type = Column(String, default='adult', nullable=False) # 'adult', 'child', 'family_member'
    dietary_preferences = Column(JSON, default=list) # e.g. ['vegetarian', 'vegan', 'halal']
    allergens = Column(JSON, default=list) # e.g. ['milk', 'peanuts', 'gluten']
    is_primary = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)
