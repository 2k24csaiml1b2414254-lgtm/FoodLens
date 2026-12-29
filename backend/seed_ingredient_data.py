from database import SessionLocal
from models.ingredient_reference import IngredientReference

from database import Base, engine, SessionLocal
from models.ingredient_reference import IngredientReference
def seed_ingredients():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        existing = (
            db.query(IngredientReference)
            .filter(
                IngredientReference.additive_code == "INS 319"
            )
            .first()
        )

        if existing:
            print("INS 319 already exists.")
            return

        ingredient = IngredientReference(
            additive_code="INS 319",
            official_name="Tertiary butylhydroquinone",
            synonym="TBHQ",
            functional_class="Antioxidant",
            description=(
                "An antioxidant food additive used to help "
                "protect foods from oxidation."
            ),
            authority="FAO/WHO JECFA and Codex GSFA",
            source_year=2025,
            source_url=(
                "https://www.fao.org/gsfaonline/"
                "additives/details.html?id=190"
            )
        )

        db.add(ingredient)
        db.commit()

        print("INS 319 seeded successfully.")

    finally:
        db.close()


if __name__ == "__main__":
    seed_ingredients()