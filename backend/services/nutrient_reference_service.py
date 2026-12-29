from sqlalchemy.orm import Session
from sqlalchemy import func
from models.nutrient_reference import NutrientReference


def get_user_references(
    db: Session,
    age: int,
    sex: str,
    weight_kg: float
):
    references = (
        db.query(NutrientReference)
        .filter(
            NutrientReference.min_age <= age,
            NutrientReference.max_age >= age,
            func.lower(NutrientReference.sex).in_(
                [sex.lower(), "all"]
            )
        )
        .all()
    )

    result = {}

    for reference in references:

        value = reference.reference_value

        # Protein requirement is weight-based
        if reference.nutrient == "protein":
            value = weight_kg * reference.reference_value

        result[reference.nutrient] = {
            "target": round(value, 2),
            "unit": (
                "g/day"
                if reference.nutrient == "protein"
                else reference.unit
            ),
            "authority": reference.authority,
            "source_year": reference.source_year
        }

    return result