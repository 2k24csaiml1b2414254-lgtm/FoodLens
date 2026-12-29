import base64
import json
import os
from typing import Any

from dotenv import load_dotenv
from groq import Groq


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError(
        "GROQ_API_KEY is not set. Add it to the .env file."
    )

client = Groq(api_key=api_key)


SYSTEM_PROMPT = """
You are FoodLens, an AI system that extracts nutrition information
from packaged-food nutrition labels.

Your task is to carefully read the nutrition table from the image.

IMPORTANT RULES:

1. Read the actual printed values from the image.
2. Preserve decimal points exactly as visible.
3. NEVER infer or guess a decimal point.
4. NEVER convert:
   65 -> 6.5
   530 -> 53.0
   05 -> 0.5
   unless the decimal point is actually visible in the image.
5. If a value is unclear, return null instead of guessing.
6. Identify the nutrient correctly.
7. Extract both:
   - Per 100 g
   - Per serving
8. Extract serving size.
9. Extract servings per pack if available.
10. Ignore %RDA, %DV and similar percentage columns.
11. Do not extract ingredients in this step.
12. Do not invent missing nutrients.
13. Return ONLY valid JSON.

Supported nutrients:

energy_kcal
protein_g
carbohydrates_g
total_sugar_g
added_sugar_g
fat_g
saturated_fat_g
trans_fat_g
fiber_g
sodium_mg

Use this exact JSON structure:

{
    "serving_size_g": null,
    "servings_per_pack": null,
    "nutrients": [
        {
            "nutrient": "protein_g",
            "per_100g": null,
            "per_serving": null
        }
    ],
    "confidence": 0.0,
    "needs_review": false
}

Confidence represents how clearly the nutrition table
can be read from the image.

If one or more important values are unclear,
set needs_review to true.
"""


def encode_image(image_path: str) -> str:
    with open(image_path, "rb") as image_file:
        return base64.b64encode(
            image_file.read()
        ).decode("utf-8")


def extract_nutrition_from_image(
    image_path: str
) -> dict[str, Any]:

    if not os.path.exists(image_path):
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    image_base64 = encode_image(image_path)

    extension = os.path.splitext(image_path)[1].lower()

    mime_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp"
    }

    mime_type = mime_types.get(
        extension,
        "image/jpeg"
    )

    response = client.chat.completions.create(
    model="qwen/qwen3.8-27b",
    temperature=0,
    max_tokens=700,
    response_format={
        "type": "json_object"
    },
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "Extract the nutrition table "
                            "from this food package image."
                        )
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": (
                                f"data:{mime_type};base64,"
                                f"{image_base64}"
                            )
                        }
                    }
                ]
            }
        ]
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError(
            "Vision model returned an empty response."
        )

    try:
        result = json.loads(content)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Vision model returned invalid JSON: {error}"
        )

    return result