from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from database import get_db
from models.user import User
from models.profile import Profile
from models.user_schema import UserCreate, ProfileCreate, ProfileUpdate
from services.nutrient_reference_service import get_user_references


router = APIRouter(
    prefix="/api/users",
    tags=["Users"]
)


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    user = User(
        name=user_data.name,
        age=user_data.age,
        sex=user_data.sex,
        height_cm=user_data.height_cm,
        weight_kg=user_data.weight_kg,
        activity_level=user_data.activity_level,
        goal=user_data.goal
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    # Automatically create primary profile
    profile = Profile(
        user_id=user.id,
        name=user.name,
        age=user.age,
        sex=user.sex,
        height_cm=user.height_cm,
        weight_kg=user.weight_kg,
        activity_level=user.activity_level,
        goal=user.goal,
        profile_type="child" if user.age < 18 else "adult",
        dietary_preferences=user_data.dietary_preferences or [],
        allergens=user_data.allergens or [],
        is_primary=True
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)

    return {
        "message": "User created successfully",
        "user_id": user.id,
        "primary_profile_id": profile.id
    }


@router.get("/{user_id}")
def get_user_profile(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Retrieve user account information and primary profile data.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Fetch or auto-create primary profile
    primary_profile = (
        db.query(Profile)
        .filter(Profile.user_id == user.id, Profile.is_primary == True)
        .first()
    )

    if not primary_profile:
        primary_profile = Profile(
            user_id=user.id,
            name=user.name,
            age=user.age,
            sex=user.sex,
            height_cm=user.height_cm,
            weight_kg=user.weight_kg,
            activity_level=user.activity_level,
            goal=user.goal,
            profile_type="child" if user.age < 18 else "adult",
            dietary_preferences=[],
            allergens=[],
            is_primary=True
        )
        db.add(primary_profile)
        db.commit()
        db.refresh(primary_profile)

    profiles_count = db.query(Profile).filter(Profile.user_id == user.id).count()

    return {
        "id": user.id,
        "name": user.name,
        "age": user.age,
        "sex": user.sex,
        "height_cm": user.height_cm,
        "weight_kg": user.weight_kg,
        "activity_level": user.activity_level,
        "goal": user.goal,
        "profile_type": primary_profile.profile_type,
        "dietary_preferences": primary_profile.dietary_preferences or [],
        "allergens": primary_profile.allergens or [],
        "primary_profile_id": primary_profile.id,
        "family_profiles_count": profiles_count,
        "created_at": user.created_at.isoformat() if user.created_at else None
    }


@router.get("/{user_id}/nutrient-references")
def get_user_nutrient_references(
    user_id: int,
    db: Session = Depends(get_db)
):
    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    references = get_user_references(
        db=db,
        age=user.age,
        sex=user.sex,
        weight_kg=user.weight_kg
    )

    return {
        "user_id": user.id,
        "nutrients": references
    }


# ==========================================
# FAMILY PROFILES ENDPOINTS
# ==========================================

@router.post("/{user_id}/profiles", status_code=status.HTTP_201_CREATED)
def create_family_profile(
    user_id: int,
    profile_data: ProfileCreate,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User account not found")

    ptype = profile_data.profile_type
    if profile_data.age < 18:
        ptype = "child"

    new_profile = Profile(
        user_id=user.id,
        name=profile_data.name,
        age=profile_data.age,
        sex=profile_data.sex,
        height_cm=profile_data.height_cm,
        weight_kg=profile_data.weight_kg,
        activity_level=profile_data.activity_level,
        goal=profile_data.goal,
        profile_type=ptype,
        dietary_preferences=profile_data.dietary_preferences or [],
        allergens=profile_data.allergens or [],
        is_primary=False
    )
    db.add(new_profile)
    db.commit()
    db.refresh(new_profile)

    return {
        "message": "Family profile created successfully",
        "profile": {
            "id": new_profile.id,
            "user_id": new_profile.user_id,
            "name": new_profile.name,
            "age": new_profile.age,
            "sex": new_profile.sex,
            "height_cm": new_profile.height_cm,
            "weight_kg": new_profile.weight_kg,
            "activity_level": new_profile.activity_level,
            "goal": new_profile.goal,
            "profile_type": new_profile.profile_type,
            "dietary_preferences": new_profile.dietary_preferences or [],
            "allergens": new_profile.allergens or [],
            "is_primary": new_profile.is_primary
        }
    }


@router.get("/{user_id}/profiles")
def list_family_profiles(
    user_id: int,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User account not found")

    profiles = (
        db.query(Profile)
        .filter(Profile.user_id == user_id)
        .order_by(Profile.is_primary.desc(), Profile.id.asc())
        .all()
    )

    # Ensure at least primary profile exists
    if not profiles:
        primary = Profile(
            user_id=user.id,
            name=user.name,
            age=user.age,
            sex=user.sex,
            height_cm=user.height_cm,
            weight_kg=user.weight_kg,
            activity_level=user.activity_level,
            goal=user.goal,
            profile_type="child" if user.age < 18 else "adult",
            is_primary=True
        )
        db.add(primary)
        db.commit()
        db.refresh(primary)
        profiles = [primary]

    return {
        "user_id": user_id,
        "profiles": [
            {
                "id": p.id,
                "name": p.name,
                "age": p.age,
                "sex": p.sex,
                "height_cm": p.height_cm,
                "weight_kg": p.weight_kg,
                "activity_level": p.activity_level,
                "goal": p.goal,
                "profile_type": p.profile_type,
                "dietary_preferences": p.dietary_preferences or [],
                "allergens": p.allergens or [],
                "is_primary": p.is_primary
            }
            for p in profiles
        ]
    }


@router.get("/{user_id}/profiles/{profile_id}")
def get_family_profile(
    user_id: int,
    profile_id: int,
    db: Session = Depends(get_db)
):
    profile = (
        db.query(Profile)
        .filter(Profile.id == profile_id, Profile.user_id == user_id)
        .first()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found or does not belong to this user")

    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "name": profile.name,
        "age": profile.age,
        "sex": profile.sex,
        "height_cm": profile.height_cm,
        "weight_kg": profile.weight_kg,
        "activity_level": profile.activity_level,
        "goal": profile.goal,
        "profile_type": profile.profile_type,
        "dietary_preferences": profile.dietary_preferences or [],
        "allergens": profile.allergens or [],
        "is_primary": profile.is_primary
    }


@router.put("/{user_id}/profiles/{profile_id}")
def update_family_profile(
    user_id: int,
    profile_id: int,
    update_data: ProfileUpdate,
    db: Session = Depends(get_db)
):
    profile = (
        db.query(Profile)
        .filter(Profile.id == profile_id, Profile.user_id == user_id)
        .first()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found or does not belong to this user")

    update_dict = update_data.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        if val is not None:
            setattr(profile, field, val)

    if profile.age < 18:
        profile.profile_type = "child"

    db.commit()
    db.refresh(profile)

    return {
        "message": "Profile updated successfully",
        "profile": {
            "id": profile.id,
            "name": profile.name,
            "age": profile.age,
            "sex": profile.sex,
            "height_cm": profile.height_cm,
            "weight_kg": profile.weight_kg,
            "activity_level": profile.activity_level,
            "goal": profile.goal,
            "profile_type": profile.profile_type,
            "dietary_preferences": profile.dietary_preferences or [],
            "allergens": profile.allergens or []
        }
    }


@router.delete("/{user_id}/profiles/{profile_id}")
def delete_family_profile(
    user_id: int,
    profile_id: int,
    db: Session = Depends(get_db)
):
    profile = (
        db.query(Profile)
        .filter(Profile.id == profile_id, Profile.user_id == user_id)
        .first()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found or does not belong to this user")

    if profile.is_primary:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete primary account profile. You can edit it instead."
        )

    db.delete(profile)
    db.commit()

    return {"message": "Profile deleted successfully", "deleted_profile_id": profile_id}