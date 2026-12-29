from pydantic import BaseModel, Field
from typing import Optional


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)

    age: int = Field(
        ge=1,
        le=120
    )

    sex: str

    height_cm: float = Field(
        gt=0,
        le=250
    )

    weight_kg: float = Field(
        gt=0,
        le=300
    )

    activity_level: str
    goal: str
    dietary_preferences: Optional[list[str]] = Field(default_factory=list)
    allergens: Optional[list[str]] = Field(default_factory=list)


class ProfileCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    age: int = Field(ge=1, le=120)
    sex: str
    height_cm: float = Field(gt=0, le=250)
    weight_kg: float = Field(gt=0, le=300)
    activity_level: str = "moderate"
    goal: str = "general_health"
    profile_type: str = "adult" # "adult", "child", "family_member"
    dietary_preferences: Optional[list[str]] = Field(default_factory=list)
    allergens: Optional[list[str]] = Field(default_factory=list)


class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    sex: Optional[str] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    activity_level: Optional[str] = None
    goal: Optional[str] = None
    profile_type: Optional[str] = None
    dietary_preferences: Optional[list[str]] = None
    allergens: Optional[list[str]] = None