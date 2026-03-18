import argparse
import sys
from typing import Optional

from dotenv import load_dotenv

from bot.client import BinanceAPIError, BinanceClientError, BinanceRequestError, BinanceFuturesClient
from bot.logging_config import setup_logging
from bot.orders import place_order_with_details
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Place Binance Futures Testnet (USDT-M) MARKET/LIMIT orders."
    )
    parser.add_argument("--symbol", help="Trading pair, e.g., BTCUSDT")
    parser.add_argument("--side", help="BUY or SELL")
    parser.add_argument("--type", dest="order_type", help="MARKET or LIMIT")
    parser.add_argument("--quantity", type=float, help="Order quantity")
    parser.add_argument("--price", type=float, default=None, help="Required for LIMIT orders")
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Start interactive prompt mode (ignores required CLI args).",
    )
    return parser.parse_args()


def _prompt_until_valid(prompt_text: str, validator, parse_fn=lambda x: x):
    while True:
        raw = input(prompt_text).strip()
        try:
            value = parse_fn(raw)
            return validator(value)
        except (ValidationError, ValueError) as exc:
            print(f"Invalid input: {exc}. Please try again.")


def collect_interactive_inputs() -> tuple[str, str, str, float, Optional[float]]:
    print("\nInteractive Order Entry")
    print("Choose side: BUY or SELL")
    symbol = _prompt_until_valid("Symbol (e.g., BTCUSDT): ", validate_symbol)
    side = _prompt_until_valid("Side [BUY/SELL]: ", validate_side)
    order_type = _prompt_until_valid("Order Type [MARKET/LIMIT]: ", validate_order_type)
    quantity = _prompt_until_valid("Quantity: ", validate_quantity, parse_fn=float)

    price: Optional[float] = None
    if order_type == "LIMIT":
        price = _prompt_until_valid("Price: ", lambda p: validate_price(p, "LIMIT"), parse_fn=float)

    return symbol, side, order_type, quantity, price


def print_request_summary(
    symbol: str, side: str, order_type: str, quantity: float, price: Optional[float]
) -> None:
    print("\nOrder Request Summary")
    print(f"symbol      : {symbol}")
    print(f"side        : {side}")
    print(f"order type  : {order_type}")
    print(f"quantity    : {quantity}")
    if order_type == "LIMIT":
        print(f"price       : {price}")


def print_response_details(response: dict) -> None:
    latest = response.get("latestOrder", {})
    order_id = latest.get("orderId") or response.get("orderId")
    status = latest.get("status") or response.get("status")
    executed_qty = latest.get("executedQty") or response.get("executedQty")
    avg_price = latest.get("avgPrice") or response.get("avgPrice")

    print("\nOrder Response Details")
    print(f"orderId     : {order_id}")
    print(f"status      : {status}")
    print(f"executedQty : {executed_qty}")
    print(f"avgPrice    : {avg_price if avg_price is not None else 'N/A'}")


def main() -> int:
    load_dotenv()
    logger = setup_logging()
    args = parse_args()

    try:
        if args.interactive:
            symbol, side, order_type, quantity, price = collect_interactive_inputs()
        else:
            if not all([args.symbol, args.side, args.order_type, args.quantity is not None]):
                raise ValidationError(
                    "Missing required arguments. Provide --symbol --side --type --quantity "
                    "or run with --interactive."
                )
            symbol = validate_symbol(args.symbol)
            side = validate_side(args.side)
            order_type = validate_order_type(args.order_type)
            quantity = validate_quantity(args.quantity)
            price = validate_price(args.price, order_type)

        print_request_summary(symbol, side, order_type, quantity, price)

        client = BinanceFuturesClient.from_env(logger=logger)
        response = place_order_with_details(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
        print_response_details(response)

        print("\nResult: SUCCESS - order submitted to Binance Futures Testnet.")
        return 0

    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"\nResult: FAILED - validation error: {exc}")
        return 1
    except BinanceAPIError as exc:
        logger.error("Binance API error: %s | payload=%s", exc, exc.payload)
        print(f"\nResult: FAILED - Binance API error ({exc.status_code}): {exc}")
        return 1
    except BinanceRequestError as exc:
        logger.error("Network/request error: %s", exc)
        print(f"\nResult: FAILED - request/network error: {exc}")
        return 1
    except BinanceClientError as exc:
        logger.error("Client error: %s", exc)
        print(f"\nResult: FAILED - client error: {exc}")
        return 1
    except Exception as exc:
        logger.exception("Unexpected error")
        print(f"\nResult: FAILED - unexpected error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
