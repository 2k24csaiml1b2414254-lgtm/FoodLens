import cv2


def process_food_image(
    input_path: str,
    output_path: str
):
    image = cv2.imread(input_path)

    if image is None:
        raise ValueError(
            "Unable to read image"
        )

    # -----------------------------------------
    # 1. Convert to grayscale
    # -----------------------------------------

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # -----------------------------------------
    # 2. Upscale image
    # -----------------------------------------

    scale = 2

    enlarged = cv2.resize(
        gray,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_CUBIC
    )

    # -----------------------------------------
    # 3. Reduce noise
    # -----------------------------------------

    denoised = cv2.GaussianBlur(
        enlarged,
        (3, 3),
        0
    )

    # -----------------------------------------
    # 4. Adaptive threshold
    # -----------------------------------------

    processed = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11
    )

    # -----------------------------------------
    # 5. Save processed image
    # -----------------------------------------

    success = cv2.imwrite(
        output_path,
        processed
    )

    if not success:
        raise ValueError(
            "Unable to save processed image"
        )

    return output_path