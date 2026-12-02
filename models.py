from typing import Literal, Optional
from pydantic import BaseModel, Field


class Medicine(BaseModel):
    id: str
    name: str
    generic_name: str
    category: str
    description: str
    price: float
    mrp: float
    discount: int
    rating: float
    delivery_minutes: int
    prescription_required: bool
    image: str
    stock: int
    dosage: str
    manufacturer: str
    pack_size: str


class Category(BaseModel):
    id: str
    name: str
    slug: str
    description: str
    icon: str
    item_count: int


class Address(BaseModel):
    label: str = "Home"
    line: str = "12th Main, Indiranagar"
    city: str = "Bengaluru"
    pincode: str = "560038"


class CartItemIn(BaseModel):
    medicine_id: str
    quantity: int = Field(ge=1, le=5)


class OrderCreate(BaseModel):
    items: list[CartItemIn]
    payment_method: Literal["upi", "card", "cod"] = "upi"
    address: Address = Address()
    prescription_id: Optional[str] = None
    doctor_callback: bool = False


class OrderItem(BaseModel):
    medicine_id: str
    name: str
    quantity: int
    price: float
    prescription_required: bool


class Order(BaseModel):
    id: str
    items: list[OrderItem]
    subtotal: float
    delivery_fee: float
    discount: float
    total: float
    payment_method: str
    address: Address
    status: str
    created_at: str
    eta_minutes: int
    prescription_id: Optional[str] = None


class TrackingStep(BaseModel):
    key: str
    label: str
    completed: bool
    current: bool
    time: Optional[str] = None


class Tracking(BaseModel):
    order_id: str
    status: str
    eta_label: str
    partner_name: str
    partner_rating: float
    partner_phone: str
    pharmacy_name: str
    steps: list[TrackingStep]


class Prescription(BaseModel):
    id: str
    filename: str
    content_type: str
    status: Literal["uploaded", "pending", "verified", "rejected"]
    uploaded_at: str


class PrescriptionCreate(BaseModel):
    filename: str
    content_type: str = "image/jpeg"


class AdminStats(BaseModel):
    total_orders: int
    revenue: float
    active_deliveries: int
    pending_prescriptions: int


class HealthResponse(BaseModel):
    status: str
    app: str
    version: str
