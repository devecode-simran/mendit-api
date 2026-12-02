from catalog import filter_medicines, find_medicine, medicines_by_category, search_medicines
from data import MEDICINES


def test_find_medicine_known_id():
    med = find_medicine("med-001")
    assert med is not None
    assert med["name"] == "Paracetamol 500mg"


def test_find_medicine_missing():
    assert find_medicine("no-such-med") is None


def test_search_matches_generic_name():
    found = search_medicines("cholecalciferol")
    assert any(m["id"] == "med-004" for m in found)


def test_search_matches_symptom_fever():
    found = search_medicines("fever")
    names = {m["name"] for m in found}
    assert "Dolo 650" in names
    assert "Calpol 650" in names


def test_filter_prescription_only():
    items = filter_medicines(MEDICINES, prescription=True)
    assert items
    assert all(m["prescription_required"] for m in items)


def test_filter_sort_price_asc():
    items = filter_medicines(MEDICINES, sort="price_asc")
    prices = [m["price"] for m in items]
    assert prices == sorted(prices)


def test_category_alias_prescription_medicines():
    items = medicines_by_category("Prescription Medicines")
    assert items
    assert all(m["category"] == "Prescription" for m in items)
