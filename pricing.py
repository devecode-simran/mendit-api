from dataclasses import dataclass

FREE_DELIVERY_THRESHOLD = 499.0
DELIVERY_FEE = 29.0
DISCOUNT_RATE = 0.05


@dataclass(frozen=True, slots=True)
class PriceQuote:
    delivery_fee: float
    discount: float
    total: float


def quote(subtotal: float) -> PriceQuote:
    """Cart totals. Free delivery + 5% off at ₹499 and above."""
    if subtotal >= FREE_DELIVERY_THRESHOLD:
        delivery_fee = 0.0
        discount = round(subtotal * DISCOUNT_RATE, 2)
    else:
        delivery_fee = 0.0 if subtotal <= 0 else DELIVERY_FEE
        discount = 0.0
    total = round(subtotal + delivery_fee - discount, 2)
    return PriceQuote(delivery_fee=delivery_fee, discount=discount, total=total)
