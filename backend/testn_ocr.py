from services.ocr_service import extract_text

IMAGE_PATH = "uploads/3de14717-37cd-42e8-a1f5-b45508a58eab.png"

text = extract_text(IMAGE_PATH)

print("\n========== OCR OUTPUT ==========\n")
print(text)
print("\n========== END OCR OUTPUT ==========\n")