from sqlalchemy import Column, Integer, String, Text

from database import Base


class IngredientReference(Base):
    __tablename__ = "ingredient_references"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    additive_code = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )

    official_name = Column(
        String,
        nullable=False
    )

    synonym = Column(
        String,
        nullable=True
    )

    functional_class = Column(
        String,
        nullable=True
    )

    description = Column(
        Text,
        nullable=True
    )

    authority = Column(
        String,
        nullable=False
    )

    source_year = Column(
        Integer,
        nullable=True
    )

    source_url = Column(
        Text,
        nullable=True
    )