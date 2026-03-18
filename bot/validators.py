import re
from typing import Optional


class ValidationError(ValueError):
    """Raised when user input is invalid."""


def validate_symbol(symbol: str) -> str:
    normalized = symbol.strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{5,20}", normalized):
        raise ValidationError(
            "Invalid symbol format. Example: BTCUSDT (alphanumeric, uppercase)."
        )
    return normalized


def validate_side(side: str) -> str:
    normalized = side.strip().upper()
    if normalized not in {"BUY", "SELL"}:
        raise ValidationError("Invalid side. Allowed values: BUY, SELL.")
    return normalized


def validate_order_type(order_type: str) -> str:
    normalized = order_type.strip().upper()
    if normalized not in {"MARKET", "LIMIT"}:
        raise ValidationError("Invalid order type. Allowed values: MARKET, LIMIT.")
    return normalized


def validate_quantity(quantity: float) -> float:
    if quantity <= 0:
        raise ValidationError("Quantity must be greater than 0.")
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        if price <= 0:
            raise ValidationError("Price must be greater than 0.")
    return price
