from typing import Optional

from data import MEDICINES

CATEGORY_ALIASES = {
    "prescription medicines": "Prescription",
    "vitamins & supplements": "Vitamins",
}

SYMPTOMS: dict[str, tuple[str, ...]] = {
    "fever": ("paracetamol", "dolo", "crocin", "calpol"),
    "headache": ("paracetamol", "dolo", "crocin", "calpol", "combiflam", "ibuprofen"),
    "pain": ("paracetamol", "dolo", "crocin", "calpol", "combiflam", "ibuprofen"),
    "cold": ("vicks", "sinarest", "cetirizine", "okacet"),
    "cough": ("vicks", "sinarest"),
    "allergy": ("cetirizine", "okacet", "montair"),
    "acidity": ("pantoprazole",),
    "diabetes": ("metformin", "accu-chek", "glucon"),
    "thyroid": ("thyronorm", "thyroxine"),
    "infection": ("azithromycin", "azithral"),
    "vitamin": ("vitamin", "shelcal", "zincovit", "cholecalciferol"),
    "baby": ("pampers", "johnson", "sebamed"),
    "wound": ("dettol", "band-aid", "betadine"),
}


def find_medicine(med_id: str) -> Optional[dict]:
    return next((m for m in MEDICINES if m["id"] == med_id), None)


def _symptom_match(query: str, medicine: dict) -> bool:
    blob = f"{medicine['name']} {medicine['generic_name']}".lower()
    for symptom, needles in SYMPTOMS.items():
        if query in symptom or symptom in query:
            if any(needle in blob for needle in needles):
                return True
    return False


def search_medicines(q: str, items: list[dict] | None = None) -> list[dict]:
    source = list(items) if items is not None else list(MEDICINES)
    query = q.strip().lower()
    if not query:
        return source
    return [
        m
        for m in source
        if query in m["name"].lower()
        or query in m["generic_name"].lower()
        or query in m["category"].lower()
        or query in m["description"].lower()
        or _symptom_match(query, m)
    ]


def filter_medicines(
    items: list[dict],
    *,
    category: Optional[str] = None,
    prescription: Optional[bool] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    max_delivery: Optional[int] = None,
    sort: Optional[str] = "popular",
) -> list[dict]:
    result = list(items)
    if category:
        result = [m for m in result if m["category"].lower() == category.lower()]
    if prescription is not None:
        result = [m for m in result if m["prescription_required"] is prescription]
    if min_price is not None:
        result = [m for m in result if m["price"] >= min_price]
    if max_price is not None:
        result = [m for m in result if m["price"] <= max_price]
    if max_delivery is not None:
        result = [m for m in result if m["delivery_minutes"] <= max_delivery]

    if sort == "price_asc":
        result.sort(key=lambda m: m["price"])
    elif sort == "price_desc":
        result.sort(key=lambda m: m["price"], reverse=True)
    elif sort == "fastest":
        result.sort(key=lambda m: m["delivery_minutes"])
    else:
        result.sort(key=lambda m: m["rating"], reverse=True)
    return result


def medicines_by_category(category: str, items: list[dict] | None = None) -> list[dict]:
    source = list(items) if items is not None else list(MEDICINES)
    found = [m for m in source if m["category"].lower() == category.lower()]
    if found:
        return found
    mapped = CATEGORY_ALIASES.get(category.lower())
    if mapped:
        return [m for m in source if m["category"] == mapped]
    return []
