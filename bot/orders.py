from typing import Any, Dict, Optional

from bot.client import BinanceFuturesClient


def place_order_with_details(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> Dict[str, Any]:
    """Place order and enrich response with queried order state when possible."""
    placed = client.place_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
    )

    order_id = placed.get("orderId")
    if not order_id:
        return placed

    try:
        latest = client.get_order(symbol=symbol, order_id=order_id)
        placed["latestOrder"] = latest
    except Exception:
        # If follow-up query fails, we still return the primary order placement response.
        pass

    return placed
