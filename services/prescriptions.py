from datetime import datetime

from errors import AppError
from models import Prescription, PrescriptionCreate
from store import store

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/jpg", "application/pdf"}
ALLOWED_SUFFIXES = (".jpg", ".jpeg", ".png", ".pdf")


def upload_prescription(payload: PrescriptionCreate, user_id: str | None = None) -> Prescription:
    ctype = payload.content_type.lower()
    filename = payload.filename.lower()
    if ctype not in ALLOWED_TYPES and not filename.endswith(ALLOWED_SUFFIXES):
        raise AppError("Only JPG, PNG or PDF files are accepted", 400)

    data = {
        "id": f"rx-{1000 + store.prescription_count() + 1}",
        "user_id": user_id,
        "filename": payload.filename,
        "content_type": payload.content_type,
        "status": "uploaded",
        "uploaded_at": datetime.now().isoformat(timespec="seconds"),
    }
    store.add_prescription(data)
    return Prescription(
        id=data["id"],
        filename=data["filename"],
        content_type=data["content_type"],
        status="uploaded",
        uploaded_at=data["uploaded_at"],
    )


def request_doctor_callback(user_id: str | None = None) -> Prescription:
    data = {
        "id": f"rx-callback-{1000 + store.prescription_count() + 1}",
        "user_id": user_id,
        "filename": "Doctor callback requested",
        "content_type": "application/json",
        "status": "pending",
        "uploaded_at": datetime.now().isoformat(timespec="seconds"),
    }
    store.add_prescription(data)
    return Prescription(id=data["id"], filename=data["filename"], content_type=data["content_type"], status="pending", uploaded_at=data["uploaded_at"])


def list_prescriptions() -> list[dict]:
    return store.list_prescriptions()
