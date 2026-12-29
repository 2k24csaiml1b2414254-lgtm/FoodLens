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
You are FoodLens, an AI system that extracts ingredient
information from packaged-food product images.

Your task is to carefully read the INGREDIENTS section
from the image.

IMPORTANT RULES:

1. Extract only ingredients that are actually visible.
2. Do not invent or guess missing ingredients.
3. Preserve the order of ingredients exactly as printed.
4. Separate individual ingredients into separate items.
5. Preserve additive codes such as INS 319, INS 621, etc.
6. If an ingredient name is unclear, return it as null
   rather than guessing.
7. Ignore nutrition tables.
8. Ignore marketing claims.
9. Ignore manufacturer information.
10. Ignore storage instructions.
11. Ignore allergen statements unless they are part of
    the ingredient declaration.
12. Return ONLY valid JSON.

For each ingredient, return:
- name
- additive_code if explicitly present
- confidence

Use this exact JSON structure:

{
    "ingredients": [
        {
            "name": "Potatoes",
            "additive_code": null,
            "confidence": 0.0
        }
    ],
    "overall_confidence": 0.0,
    "needs_review": false
}

If no ingredient section can be reliably identified:

{
    "ingredients": [],
    "overall_confidence": 0.0,
    "needs_review": true
}
"""


def encode_image(image_path: str) -> str:
    with open(image_path, "rb") as image_file:
        return base64.b64encode(
            image_file.read()
        ).decode("utf-8")


def extract_ingredients_from_image(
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
        max_tokens=500,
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
                            "Extract the ingredients section "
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