from services.ocr_normalizer import (
    normalize_ocr_text
)


sample_text = """
|) (NUTRITIONAL INFORMATION oa

‘| Serving Size: 30 g (approx. 15 chips)

ive Servings Per Pack: About 2

Per 100g | PerServing| %RDAX

Protein() | 65 | 20 | a%

Carbohyérate(@) | 530 | 159 | 6%

Total Sugas(ay) [| 05 | 02 | = |

Added Sugars) [00 | 00 Tm

Sodium (mg) | 680 | 204 | 10%)
"""


result = normalize_ocr_text(
    sample_text
)


print(
    "\n========== NORMALIZED OCR ==========\n"
)

print(result)

print(
    "\n=====================================\n"
)