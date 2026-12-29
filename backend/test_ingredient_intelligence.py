from database import SessionLocal

from services.ingredient_intelligence_service import (
    analyze_ingredients
)


IMAGE_PATH = r"P:\Foodlens\backend\uploads\3de14717-37cd-42e8-a1f5-b45508a58eab.png"


db = SessionLocal()

try:

    result = analyze_ingredients(
        db=db,
        image_path=IMAGE_PATH
    )

    print(result)

finally:

    db.close()