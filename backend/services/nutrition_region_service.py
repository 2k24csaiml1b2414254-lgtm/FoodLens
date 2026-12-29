import cv2
import pytesseract


def find_nutrition_region(image_path: str):
    """
    Find the approximate region containing
    the nutrition information using OCR.
    """

    image = cv2.imread(image_path)

    if image is None:
        raise ValueError("Unable to read image")

    data = pytesseract.image_to_data(
        image,
        config="--psm 6",
        output_type=pytesseract.Output.DICT
    )

    nutrition_keywords = [
        "nutritional",
        "nutrition",
        "information"
    ]

    matched_boxes = []

    for i, word in enumerate(data["text"]):

        if not word:
            continue

        cleaned = word.strip().lower()

        for keyword in nutrition_keywords:

            if keyword in cleaned:

                x = data["left"][i]
                y = data["top"][i]
                w = data["width"][i]
                h = data["height"][i]

                matched_boxes.append(
                    (x, y, w, h)
                )

                break

    if not matched_boxes:
        return None

    # -----------------------------------------
    # Combine detected keyword regions
    # -----------------------------------------

    x_values = [
        box[0]
        for box in matched_boxes
    ]

    y_values = [
        box[1]
        for box in matched_boxes
    ]

    right_values = [
        box[0] + box[2]
        for box in matched_boxes
    ]

    bottom_values = [
        box[1] + box[3]
        for box in matched_boxes
    ]

    x1 = min(x_values)
    y1 = min(y_values)

    x2 = max(right_values)
    y2 = max(bottom_values)

    # -----------------------------------------
    # Expand region around the heading
    # -----------------------------------------

    image_height, image_width = image.shape[:2]

    padding_x = int(image_width * 0.05)
    padding_top = int(image_height * 0.01)
    padding_bottom = int(image_height * 0.30)

    x1 = max(0, x1 - padding_x)
    y1 = max(0, y1 - padding_top)

    x2 = min(
        image_width,
        x2 + padding_x
    )

    y2 = min(
        image_height,
        y2 + padding_bottom
    )

    cropped = image[
        y1:y2,
        x1:x2
    ]

    if cropped.size == 0:
        return None

    return cropped