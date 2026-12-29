from database import SessionLocal

from models.user import User

from services.nutrition_ai_extractor import (
    extract_nutrition_from_image
)

from services.nutrition_converter import (
    convert_ai_result_to_nutrition
)

from services.nutrition_validation_service import (
    validate_nutrition_data
)

from services.nutrient_reference_service import (
    get_user_references
)

from services.food_analysis_service import (
    analyze_food_for_user
)


IMAGE_PATH = r"P:\Foodlens\backend\uploads\3de14717-37cd-42e8-a1f5-b45508a58eab.png"


db = SessionLocal()

try:

    # -------------------------------------------------
    # 1. Extract nutrition from food image
    # -------------------------------------------------

    ai_result = extract_nutrition_from_image(
        IMAGE_PATH
    )

    nutrition = convert_ai_result_to_nutrition(
        ai_result
    )

    # -------------------------------------------------
    # 2. Validate extracted nutrition
    # -------------------------------------------------

    validation = validate_nutrition_data(
        nutrition
    )

    # -------------------------------------------------
    # 3. Get user
    # -------------------------------------------------

    user = db.query(User).first()

    if user is None:
        raise ValueError(
            "No user found in database."
        )

    # -------------------------------------------------
    # 4. Get personalized nutrient references
    # -------------------------------------------------

    references = get_user_references(
        db=db,
        age=user.age,
        sex=user.sex,
        weight_kg=user.weight_kg
    )

    # -------------------------------------------------
    # 5. Analyze food for this user
    # -------------------------------------------------

    analysis = analyze_food_for_user(
        nutrition=nutrition,
        references=references
    )

    # -------------------------------------------------
    # 6. Display results
    # -------------------------------------------------

    print()
    print("========== PERSONALIZED FOOD ANALYSIS ==========")
    print()

    print(
        f"User: {user.name}"
    )

    print(
        f"Age: {user.age}"
    )

    print(
        f"Weight: {user.weight_kg} kg"
    )

    print()

    print("----- Personalized Analysis -----")
    print()

    for nutrient, result in analysis.items():

        print(
            f"{nutrient}:"
        )

        print(
            f"  Food amount: "
            f"{result['food_amount']} "
            f"{result['food_unit']}"
        )

        print(
            f"  Daily reference: "
            f"{result['daily_reference']} "
            f"{result['daily_reference_unit']}"
        )

        print(
            f"  Percentage: "
            f"{result['percentage']}%"
        )

        print()

    print("----- Validation -----")
    print()

    for nutrient, result in validation.items():

        print(
            f"{nutrient}: "
            f"{result['status']}"
        )

    print()
    print("===============================================")

finally:

    db.close()