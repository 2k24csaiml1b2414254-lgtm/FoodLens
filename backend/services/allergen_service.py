from typing import Any
import re

ALLERGEN_KEYWORDS = {
    "milk": ["milk", "dairy", "whey", "casein", "caseinate", "butter", "cream", "cheese", "lactose", "curd", "ghee", "milkfat", "skimmed milk", "buttermilk"],
    "peanuts": ["peanut", "peanuts", "arachis", "groundnut", "groundnuts"],
    "tree_nuts": ["almond", "almonds", "walnut", "walnuts", "cashew", "cashews", "hazelnut", "hazelnuts", "pistachio", "pistachios", "pecan", "pecans", "macadamia", "macadamias", "chestnut", "chestnuts", "brazil nut", "brazil nuts", "praline", "nut", "nuts"],
    "soy": ["soy", "soya", "soybean", "soybeans", "edamame", "tofu", "tempeh", "miso"],
    "gluten": ["wheat", "gluten", "barley", "rye", "spelt", "semolina", "maida", "atta", "flour", "malt"],
    "eggs": ["egg", "eggs", "albumen", "egg yolk", "egg white", "ovalbumin", "mayonnaise"],
    "fish": ["fish", "fishes", "salmon", "tuna", "cod", "mackerel", "anchovy", "anchovies", "sardine", "sardines", "tilapia", "trout", "haddock"],
    "shellfish": ["shrimp", "shrimps", "prawn", "prawns", "crab", "crabs", "lobster", "lobsters", "oyster", "oysters", "clam", "clams", "mussel", "mussels", "scallop", "scallops", "krill", "crayfish"],
    "sesame": ["sesame", "sesames", "tahini", "til"]
}

NON_VEG_KEYWORDS = [
    "meat", "chicken", "beef", "pork", "mutton", "lamb", "turkey", "duck",
    "fish", "salmon", "tuna", "prawn", "shrimp", "gelatin", "gelatine",
    "animal fat", "lard", "tallow", "carmine", "cochineal", "bacon", "ham"
]

ANIMAL_DERIVED_KEYWORDS = NON_VEG_KEYWORDS + [
    "milk", "butter", "cheese", "whey", "casein", "cream", "lactose", "ghee",
    "egg", "eggs", "albumen", "honey", "beeswax", "shellac"
]

def check_allergens_and_preferences(
    ingredients_text: str | None,
    user_allergens: list[str] | None = None,
    dietary_preferences: list[str] | None = None
) -> dict[str, Any]:
    """
    Screen package ingredients for configured user allergens and dietary preferences.
    Never assumes safety if ingredient data is missing.
    """
    user_allergens = [a.lower().strip() for a in (user_allergens or []) if a]
    dietary_preferences = [p.lower().strip() for p in (dietary_preferences or []) if p]

    if not ingredients_text or not ingredients_text.strip():
        return {
            "applicable": bool(user_allergens or dietary_preferences),
            "allergen_warning": False,
            "dietary_warning": False,
            "status": "incomplete",
            "allergen_matches": [],
            "dietary_conflicts": [],
            "disclaimer": "Allergen assessment may be incomplete because ingredient information is unavailable.",
            "message": "No ingredient information available for screening."
        }

    text_lower = ingredients_text.lower()
    matched_allergens = []

    for allergen in user_allergens:
        search_key = allergen.replace(" ", "_").replace("-", "_")
        keywords = ALLERGEN_KEYWORDS.get(search_key, [allergen])
        for kw in keywords:
            pattern = r"\b" + re.escape(kw) + r"\b"
            if re.search(pattern, text_lower):
                matched_allergens.append({
                    "allergen": allergen,
                    "matched_term": kw,
                    "severity": "caution",
                    "note": f"Potential allergen match detected for configured allergen: {allergen} (found '{kw}')"
                })
                break

    dietary_conflicts = []
    if "vegan" in dietary_preferences:
        for kw in ANIMAL_DERIVED_KEYWORDS:
            pattern = r"\b" + re.escape(kw) + r"\b"
            if re.search(pattern, text_lower):
                dietary_conflicts.append({
                    "preference": "vegan",
                    "matched_term": kw,
                    "note": f"Ingredient '{kw}' conflicts with configured vegan preference."
                })
                break
    elif "vegetarian" in dietary_preferences:
        for kw in NON_VEG_KEYWORDS:
            pattern = r"\b" + re.escape(kw) + r"\b"
            if re.search(pattern, text_lower):
                dietary_conflicts.append({
                    "preference": "vegetarian",
                    "matched_term": kw,
                    "note": f"Ingredient '{kw}' conflicts with configured vegetarian preference."
                })
                break

    has_allergen = len(matched_allergens) > 0
    has_dietary = len(dietary_conflicts) > 0

    return {
        "applicable": bool(user_allergens or dietary_preferences),
        "allergen_warning": has_allergen,
        "dietary_warning": has_dietary,
        "status": "match_detected" if (has_allergen or has_dietary) else "clear",
        "allergen_matches": matched_allergens,
        "dietary_conflicts": dietary_conflicts,
        "disclaimer": "This screening checks package-reported ingredient text and is not a clinical allergy test or guarantee of absence of cross-contamination.",
        "message": "Potential allergen match detected" if has_allergen else ("Dietary preference conflict detected" if has_dietary else "No allergen or dietary conflicts detected.")
    }
