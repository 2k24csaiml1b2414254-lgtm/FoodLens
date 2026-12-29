from sqlalchemy.orm import Session

from models.ingredient_reference import IngredientReference


def get_additive_reference(
    db: Session,
    additive_code: str
):
    """
    Look up an additive by its normalized INS code.
    """

    if not additive_code:
        return None

    code = additive_code.strip().upper()

    reference = (
        db.query(IngredientReference)
        .filter(
            IngredientReference.additive_code == code
        )
        .first()
    )

    if reference is None:
        return None

    return {
        "additive_code": reference.additive_code,
        "official_name": reference.official_name,
        "synonym": reference.synonym,
        "functional_class": reference.functional_class,
        "description": reference.description,
        "authority": reference.authority,
        "source_year": reference.source_year,
        "source_url": reference.source_url
    }


def get_additive_references(
    db: Session,
    additive_codes: list[str]
):
    """
    Look up multiple normalized additive codes.
    """

    results = {}

    for code in additive_codes:
        if not code:
            continue

        reference = get_additive_reference(
            db=db,
            additive_code=code
        )

        if reference:
            results[code] = reference

    return results