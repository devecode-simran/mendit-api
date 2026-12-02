from fastapi import APIRouter, Depends

from deps import admin_user, get_current_user
from models import Prescription, PrescriptionCreate
from services import prescriptions as prescription_service

router = APIRouter(prefix="/api/prescriptions", tags=["prescriptions"])


@router.post("", response_model=Prescription)
def upload_prescription(payload: PrescriptionCreate, user: dict = Depends(get_current_user)) -> Prescription:
    return prescription_service.upload_prescription(payload, user_id=user["id"])


@router.post("/callback", response_model=Prescription)
def request_callback(user: dict = Depends(get_current_user)) -> Prescription:
    return prescription_service.request_doctor_callback(user_id=user["id"])


@router.get("")
def list_prescriptions(_: dict = Depends(admin_user)):
    return prescription_service.list_prescriptions()
