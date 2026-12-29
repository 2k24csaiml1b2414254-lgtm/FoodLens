from services.ingredient_ai_extractor import (
    extract_ingredients_from_image
)


IMAGE_PATH = r"P:\Foodlens\backend\uploads\3de14717-37cd-42e8-a1f5-b45508a58eab.png"


result = extract_ingredients_from_image(
    IMAGE_PATH
)

print(result)