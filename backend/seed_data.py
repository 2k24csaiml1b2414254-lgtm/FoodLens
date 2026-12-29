from database import SessionLocal, Base, engine
from models.nutrient_reference import NutrientReference


Base.metadata.create_all(bind=engine)


def seed_database():
    db = SessionLocal()

    try:
        # Avoid duplicate data
        existing = db.query(NutrientReference).count()

        if existing > 0:
            print("Nutrient reference data already exists.")
            return

        references = [
            # -------------------------
            # PROTEIN
            # -------------------------

            NutrientReference(
                nutrient="protein",
                min_age=19,
                max_age=59,
                sex="male",
                reference_value=0.83,
                unit="g/kg/day",
                authority="ICMR-NIN RDA 2020",
                source_year=2020
            ),

            NutrientReference(
                nutrient="protein",
                min_age=19,
                max_age=59,
                sex="female",
                reference_value=0.83,
                unit="g/kg/day",
                authority="ICMR-NIN RDA 2020",
                source_year=2020
            ),

            # -------------------------
            # DIETARY FIBER
            # -------------------------

            NutrientReference(
                nutrient="fiber",
                min_age=19,
                max_age=59,
                sex="male",
                reference_value=40,
                unit="g/day",
                authority="ICMR-NIN RDA 2020",
                source_year=2020
            ),

            NutrientReference(
                nutrient="fiber",
                min_age=19,
                max_age=59,
                sex="female",
                reference_value=30,
                unit="g/day",
                authority="ICMR-NIN RDA 2020",
                source_year=2020
            ),

            # -------------------------
            # SODIUM
            # -------------------------

            NutrientReference(
                nutrient="sodium",
                min_age=18,
                max_age=120,
                sex="all",
                reference_value=2000,
                unit="mg/day",
                authority="WHO",
                source_year=2026
            )
        ]

        db.add_all(references)
        db.commit()

        print("Nutrient reference data inserted successfully.")

    except Exception as e:
        db.rollback()
        print("Error:", e)

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()