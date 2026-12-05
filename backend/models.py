import math

from pydantic import BaseModel, field_validator

VALID_ORDER_STATUSES = ["Pending", "Processing", "Delivered", "Cancelled"]
VALID_CUSTOMER_STATUSES = ["Active", "Inactive"]
VALID_PAYMENT_STATUSES = ["Paid", "Unpaid"]

ALLOWED_ORDER_TRANSITIONS = {
    "Pending": {"Processing", "Delivered", "Cancelled"},
    "Processing": {"Delivered", "Cancelled"},
    "Delivered": set(),
    "Cancelled": set(),
}


class OrderStatusUpdate(BaseModel):
    """Body of the request used to change an order's status."""
    status: str

    @field_validator("status")
    @classmethod
    def normalize_status(cls, value: str) -> str:
        # Accept "delivered", "DELIVERED", " Delivered " -> "Delivered"
        lookup = {s.lower(): s for s in VALID_ORDER_STATUSES}
        match = lookup.get(value.strip().lower())
        if match is None:
            raise ValueError(
                f"Invalid status '{value}'. Allowed: {', '.join(VALID_ORDER_STATUSES)}"
            )
        return match


class CustomerStatusUpdate(BaseModel):
    """Body of the request used to change a customer's status."""
    status: str

    @field_validator("status")
    @classmethod
    def normalize_status(cls, value: str) -> str:
        lookup = {s.lower(): s for s in VALID_CUSTOMER_STATUSES}
        match = lookup.get(value.strip().lower())
        if match is None:
            raise ValueError(
                f"Invalid status '{value}'. Allowed: "
                f"{', '.join(VALID_CUSTOMER_STATUSES)}"
            )
        return match


class InvoicePaymentStatusUpdate(BaseModel):
    """Body of the request used to change an invoice's payment status."""
    payment_status: str

    @field_validator("payment_status")
    @classmethod
    def normalize_payment_status(cls, value: str) -> str:
        lookup = {s.lower(): s for s in VALID_PAYMENT_STATUSES}
        match = lookup.get(value.strip().lower())
        if match is None:
            raise ValueError(
                f"Invalid payment_status '{value}'. Allowed: "
                f"{', '.join(VALID_PAYMENT_STATUSES)}"
            )
        return match


class InvoiceCustomerUpdate(BaseModel):
    """Body of the request used to reassign an invoice to a customer."""
    customer_id: int

    @field_validator("customer_id")
    @classmethod
    def validate_customer_id(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("customer_id must be a positive integer")
        return value


class OrderAmountUpdate(BaseModel):
    """Body of the request used to change an order's amount in euros."""
    amount: float

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: float) -> float:
        if not math.isfinite(value) or value <= 0:
            raise ValueError("amount must be a finite number greater than 0")
        return value


class ProductPriceUpdate(BaseModel):
    """Body of the request used to change a product's price in euros."""
    price: float

    @field_validator("price")
    @classmethod
    def validate_price(cls, value: float) -> float:
        if not math.isfinite(value) or value <= 0:
            raise ValueError("price must be a finite number greater than 0")
        return value


class ProductStockUpdate(BaseModel):
    """Body of the request used to change a product's stock quantity."""
    stock: int

    @field_validator("stock")
    @classmethod
    def validate_stock(cls, value: int) -> int:
        if isinstance(value, bool) or value < 0:
            raise ValueError("stock must be a non-negative integer")
        return value