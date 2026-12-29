from database import SessionLocal

from services.ingredient_reference_service import (
    get_additive_reference
)


db = SessionLocal()

try:
    result = get_additive_reference(
        db=db,
        additive_code="INS 319"
    )

    print(result)

finally:
    db.close()