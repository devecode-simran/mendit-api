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


class SavedAddress(Address):
    id: str
    user_id: str
    is_default: bool = False


class Payment(BaseModel):
    id: str
    order_id: str
    user_id: Optional[str] = None
    method: str
    status: str
    amount: float
    reference: str
    created_at: str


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
    user_id: Optional[str] = None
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
    payment: Optional[Payment] = None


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
    customers: int = 0
    weekly_volume: list[int] = Field(default_factory=lambda: [0, 0, 0, 0, 0, 0, 0])
    delivered_share: float = 0


class HealthResponse(BaseModel):
    status: str
    app: str
    version: str
    database: str = "ok"


class UserPublic(BaseModel):
    id: str
    name: str
    email: str
    phone: str = ""
    role: str


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    phone: str = ""


class LoginRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserPublic


class AnalyticsEventIn(BaseModel):
    name: str
    props: Optional[dict] = None
    created_at: Optional[str] = None


class AnalyticsBatch(BaseModel):
    events: list[AnalyticsEventIn]


class ProductMetrics(BaseModel):
    adds: int
    checkouts: int
    purchases: int
    cart_conversion: float
    checkout_conversion: float
    rx_opens: int
    rx_completed: int
    rx_abandon: int
    rx_dropoff: float
    aov: float
    gmv: float
    fd_nudges: int
    fd_unlocks: int
    fd_uplift: float
    fd_share: float
    event_count: int
