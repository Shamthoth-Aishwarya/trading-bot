#!/usr/bin/env python3
"""
trading_bot — Binance Futures Testnet CLI
==========================================

Usage examples:
  python -m bot.cli place --symbol BTCUSDT --side BUY  --type MARKET --qty 0.01
  python -m bot.cli place --symbol BTCUSDT --side SELL --type LIMIT  --qty 0.01 --price 90000
  python -m bot.cli place --symbol ETHUSDT --side SELL --type STOP_MARKET --qty 0.1 --price 2800
  python -m bot.cli orders --symbol BTCUSDT
  python -m bot.cli account
"""

import argparse
import os
import sys
import json

# Allow running as `python -m bot.cli` from the project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from bot.client import BinanceFuturesClient, BinanceAPIError, BinanceNetworkError
from bot.orders import place_order
from bot.validators import validate_all, ValidationError
from bot.logging_config import setup_logger

logger = setup_logger("trading_bot.cli")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_client() -> BinanceFuturesClient:
    api_key = os.environ.get("BINANCE_API_KEY", "").strip()
    api_secret = os.environ.get("BINANCE_API_SECRET", "").strip()
    if not api_key or not api_secret:
        print(
            "\n  ⚠️  Missing credentials.\n"
            "  Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables.\n"
        )
        sys.exit(1)
    return BinanceFuturesClient(api_key, api_secret)


def _banner() -> None:
    print(
        "\n"
        "╔══════════════════════════════════════════════╗\n"
        "║   🤖  Binance Futures Testnet Trading Bot    ║\n"
        "╚══════════════════════════════════════════════╝"
    )


# ---------------------------------------------------------------------------
# Sub-command handlers
# ---------------------------------------------------------------------------

def cmd_place(args: argparse.Namespace) -> None:
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=str(args.qty),
            price=str(args.price) if args.price is not None else None,
        )
    except ValidationError as exc:
        print(f"\n  ❌  VALIDATION ERROR — {exc}\n")
        logger.warning("Validation failed: %s", exc)
        sys.exit(1)

    client = _get_client()
    result = place_order(
        client=client,
        symbol=params["symbol"],
        side=params["side"],
        order_type=params["order_type"],
        quantity=params["quantity"],
        price=params["price"],
    )
    sys.exit(0 if result["success"] else 1)


def cmd_orders(args: argparse.Namespace) -> None:
    client = _get_client()
    try:
        symbol = args.symbol.upper() if args.symbol else None
        open_orders = client.get_open_orders(symbol=symbol)
        if not open_orders:
            print("\n  ℹ️  No open orders found.\n")
            return
        print(f"\n  Open orders ({len(open_orders)}):")
        print("─" * 60)
        for o in open_orders:
            print(
                f"  [{o.get('orderId')}] {o.get('symbol')} {o.get('side')} {o.get('type')} "
                f"qty={o.get('origQty')} price={o.get('price')} status={o.get('status')}"
            )
        print("─" * 60 + "\n")
    except (BinanceAPIError, BinanceNetworkError) as exc:
        print(f"\n  ❌  ERROR — {exc}\n")
        sys.exit(1)


def cmd_account(args: argparse.Namespace) -> None:
    client = _get_client()
    try:
        acc = client.get_account()
        print(f"\n  Total Wallet Balance : {acc.get('totalWalletBalance', 'N/A')} USDT")
        print(f"  Available Balance   : {acc.get('availableBalance', 'N/A')} USDT")
        print(f"  Total Unrealized PnL: {acc.get('totalUnrealizedProfit', 'N/A')} USDT\n")
    except (BinanceAPIError, BinanceNetworkError) as exc:
        print(f"\n  ❌  ERROR — {exc}\n")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet CLI — place and manage orders.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = parser.add_subparsers(dest="command", required=True, metavar="<command>")

    # ── place ──────────────────────────────────────────────────────────────
    p_place = sub.add_parser("place", help="Place a new order")
    p_place.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    p_place.add_argument(
        "--side", required=True, choices=["BUY", "SELL"], type=str.upper, help="BUY or SELL"
    )
    p_place.add_argument(
        "--type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        type=str.upper,
        help="Order type",
    )
    p_place.add_argument("--qty", required=True, type=float, help="Order quantity")
    p_place.add_argument(
        "--price",
        type=float,
        default=None,
        help="Limit price (required for LIMIT / STOP_MARKET)",
    )

    # ── orders ─────────────────────────────────────────────────────────────
    p_orders = sub.add_parser("orders", help="List open orders")
    p_orders.add_argument("--symbol", default=None, help="Filter by symbol")

    # ── account ────────────────────────────────────────────────────────────
    sub.add_parser("account", help="Show account balance summary")

    return parser


def main() -> None:
    _banner()
    parser = build_parser()
    args = parser.parse_args()

    dispatch = {
        "place": cmd_place,
        "orders": cmd_orders,
        "account": cmd_account,
    }
    dispatch[args.command](args)


if __name__ == "__main__":
    main()
