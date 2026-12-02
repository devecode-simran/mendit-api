from fastapi import APIRouter

from models import Prescription, PrescriptionCreate
from services import prescriptions as prescription_service

router = APIRouter(prefix="/api/prescriptions", tags=["prescriptions"])


@router.post("", response_model=Prescription)
def upload_prescription(payload: PrescriptionCreate) -> Prescription:
    return prescription_service.upload_prescription(payload)


@router.post("/callback", response_model=Prescription)
def request_callback() -> Prescription:
    return prescription_service.request_doctor_callback()


@router.get("")
def list_prescriptions():
    return prescription_service.list_prescriptions()
