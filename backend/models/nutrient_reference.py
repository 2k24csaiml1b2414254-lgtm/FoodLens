from sqlalchemy import Column, Integer, String, Float

from database import Base


class NutrientReference(Base):
    __tablename__ = "nutrient_references"

    id = Column(Integer, primary_key=True, index=True)

    nutrient = Column(String, nullable=False)

    min_age = Column(Integer, nullable=False)
    max_age = Column(Integer, nullable=False)

    sex = Column(String, nullable=False)

    reference_value = Column(Float, nullable=False)
    unit = Column(String, nullable=False)

    authority = Column(String, nullable=False)
    source_year = Column(Integer, nullable=False)