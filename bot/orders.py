"""Order orchestration layer.

Sits between the CLI and the raw API client.
Handles pretty-printing and structured result dicts.
"""

from typing import Optional

from .client import BinanceFuturesClient, BinanceAPIError, BinanceNetworkError
from .logging_config import setup_logger

logger = setup_logger("trading_bot.orders")


def _fmt_float(value) -> str:
    try:
        return f"{float(value):,.8f}".rstrip("0").rstrip(".")
    except (TypeError, ValueError):
        return str(value)


def print_order_summary(params: dict) -> None:
    print("\n" + "─" * 52)
    print("  📋  ORDER REQUEST SUMMARY")
    print("─" * 52)
    print(f"  Symbol     : {params['symbol']}")
    print(f"  Side       : {params['side']}")
    print(f"  Type       : {params['order_type']}")
    print(f"  Quantity   : {_fmt_float(params['quantity'])}")
    if params.get("price"):
        label = "Stop Price" if params["order_type"] == "STOP_MARKET" else "Price"
        print(f"  {label:<10} : {_fmt_float(params['price'])}")
    print("─" * 52)


def print_order_response(response: dict) -> None:
    print("\n" + "─" * 52)
    print("  ✅  ORDER RESPONSE")
    print("─" * 52)
    print(f"  Order ID   : {response.get('orderId', 'N/A')}")
    print(f"  Client OID : {response.get('clientOrderId', 'N/A')}")
    print(f"  Symbol     : {response.get('symbol', 'N/A')}")
    print(f"  Side       : {response.get('side', 'N/A')}")
    print(f"  Type       : {response.get('type', 'N/A')}")
    print(f"  Status     : {response.get('status', 'N/A')}")
    print(f"  Orig Qty   : {_fmt_float(response.get('origQty', 0))}")
    print(f"  Exec Qty   : {_fmt_float(response.get('executedQty', 0))}")
    avg = response.get("avgPrice") or response.get("price") or "N/A"
    print(f"  Avg Price  : {_fmt_float(avg) if avg != 'N/A' else 'N/A'}")
    print(f"  Time       : {response.get('updateTime', 'N/A')}")
    print("─" * 52)


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> dict:
    """High-level order placement with rich console output.

    Returns a result dict with keys: success, order_id, status, raw.
    """
    print_order_summary(
        {"symbol": symbol, "side": side, "order_type": order_type, "quantity": quantity, "price": price}
    )

    try:
        if order_type == "STOP_MARKET":
            raw = client.place_order(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                stop_price=price,
            )
        else:
            raw = client.place_order(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
            )

        print_order_response(raw)
        print(f"\n  🚀  SUCCESS — Order {raw.get('orderId')} placed ({raw.get('status')})\n")
        logger.info("Order success | orderId=%s status=%s", raw.get("orderId"), raw.get("status"))
        return {"success": True, "order_id": raw.get("orderId"), "status": raw.get("status"), "raw": raw}

    except BinanceAPIError as exc:
        print(f"\n  ❌  API ERROR — {exc.message} (code {exc.code})\n")
        logger.error("API error during order placement: %s", exc)
        return {"success": False, "error": str(exc), "raw": None}

    except BinanceNetworkError as exc:
        print(f"\n  ❌  NETWORK ERROR — {exc}\n")
        logger.error("Network error during order placement: %s", exc)
        return {"success": False, "error": str(exc), "raw": None}
