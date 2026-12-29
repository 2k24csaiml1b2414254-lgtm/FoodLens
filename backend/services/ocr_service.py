import cv2
import pytesseract

from services.nutrition_region_service import (
    find_nutrition_region
)


pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_text(image_path: str) -> str:

    # ==========================================
    # 1. Try to find nutrition table
    # ==========================================

    nutrition_region = find_nutrition_region(
        image_path
    )

    # ==========================================
    # 2. If found, OCR only that region
    # ==========================================

    if nutrition_region is not None:

        image = nutrition_region

    # ==========================================
    # 3. Otherwise use complete image
    # ==========================================

    else:

        image = cv2.imread(image_path)

        if image is None:
            raise ValueError(
                "Unable to read image for OCR"
            )

    # ==========================================
    # 4. OCR
    # ==========================================

    text = pytesseract.image_to_string(
        image,
        config="--psm 6"
    )

    return text.strip()