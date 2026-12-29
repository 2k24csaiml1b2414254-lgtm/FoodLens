from pydantic import BaseModel
from typing import Optional


class NutrientValues(BaseModel):

    energy_kcal: Optional[float] = None

    protein_g: Optional[float] = None
    carbohydrates_g: Optional[float] = None

    total_sugar_g: Optional[float] = None
    added_sugar_g: Optional[float] = None

    fat_g: Optional[float] = None
    saturated_fat_g: Optional[float] = None
    trans_fat_g: Optional[float] = None

    fiber_g: Optional[float] = None

    sodium_mg: Optional[float] = None


class NutritionData(BaseModel):

    serving_size_g: Optional[float] = None
    servings_per_pack: Optional[float] = None

    per_100g: NutrientValues
    per_serving: NutrientValues