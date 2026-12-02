from typing import Optional

from fastapi import APIRouter, Query

from catalog import filter_medicines, medicines_by_category, search_medicines
from errors import AppError
from store import store

router = APIRouter(prefix="/api", tags=["catalog"])


def _catalogue() -> list[dict]:
    return store.list_medicines()


@router.get("/medicines")
def list_medicines(
    category: Optional[str] = None,
    prescription: Optional[bool] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    max_delivery: Optional[int] = None,
    sort: Optional[str] = Query(default="popular"),
):
    return filter_medicines(
        _catalogue(),
        category=category,
        prescription=prescription,
        min_price=min_price,
        max_price=max_price,
        max_delivery=max_delivery,
        sort=sort,
    )


@router.get("/medicines/search")
def search(q: str = ""):
    return search_medicines(q, items=_catalogue())


@router.get("/medicines/{med_id}")
def get_medicine(med_id: str):
    med = store.get_medicine(med_id)
    if not med:
        raise AppError("Medicine not found", 404)
    return med


@router.get("/categories")
def list_categories():
    return store.list_categories()


@router.get("/categories/{category}/medicines")
def by_category(category: str):
    return medicines_by_category(category, items=_catalogue())
