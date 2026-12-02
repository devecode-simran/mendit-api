from datetime import datetime

from errors import AppError
from models import Prescription, PrescriptionCreate
from store import store

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/jpg", "application/pdf"}
ALLOWED_SUFFIXES = (".jpg", ".jpeg", ".png", ".pdf")


def upload_prescription(payload: PrescriptionCreate) -> Prescription:
    ctype = payload.content_type.lower()
    filename = payload.filename.lower()
    if ctype not in ALLOWED_TYPES and not filename.endswith(ALLOWED_SUFFIXES):
        raise AppError("Only JPG, PNG or PDF files are accepted", 400)

    rx = Prescription(
        id=f"rx-{1000 + store.prescription_count() + 1}",
        filename=payload.filename,
        content_type=payload.content_type,
        status="uploaded",
        uploaded_at=datetime.now().isoformat(timespec="seconds"),
    )
    store.add_prescription(rx.model_dump())
    return rx


def request_doctor_callback() -> Prescription:
    rx = Prescription(
        id=f"rx-callback-{1000 + store.prescription_count() + 1}",
        filename="Doctor callback requested",
        content_type="application/json",
        status="pending",
        uploaded_at=datetime.now().isoformat(timespec="seconds"),
    )
    store.add_prescription(rx.model_dump())
    return rx


def list_prescriptions() -> list[dict]:
    return store.list_prescriptions()
