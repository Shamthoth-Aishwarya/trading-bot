# 🤖 Binance Futures Testnet Trading Bot

A clean, production-style Python CLI for placing and managing orders on the **Binance Futures USDT-M Testnet**.

---

## Features

| Feature | Details |
|---|---|
| Order types | `MARKET`, `LIMIT`, `STOP_MARKET` (bonus) |
| Sides | `BUY` / `SELL` |
| Layers | Separate `client`, `orders`, `validators`, `cli` modules |
| Logging | Rotating file log + coloured console (INFO+) |
| Error handling | API errors, network failures, invalid input all caught cleanly |
| Zero extra deps | Only `requests` — no heavyweight SDK required |

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper (signing, requests, error mapping)
│   ├── orders.py          # Order orchestration + pretty console output
│   ├── validators.py      # Input validation — raises ValidationError on bad data
│   ├── logging_config.py  # Rotating file handler + console handler setup
│   └── cli.py             # argparse CLI entry point
├── logs/
│   └── trading_bot.log    # Auto-created on first run
├── README.md
└── requirements.txt
```

---

## Setup

### 1. Get Testnet Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Sign in with your GitHub account
3. Click **API Key** → copy your key and secret

### 2. Install Dependencies

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Set Environment Variables

```bash
# Linux / macOS
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"

# Windows (PowerShell)
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_api_secret_here"
```

---

## Usage

All commands are run from the **project root** (`trading_bot/`):

```bash
python -m bot.cli <command> [options]
```

### Place a MARKET order

```bash
python -m bot.cli place --symbol BTCUSDT --side BUY --type MARKET --qty 0.01
```

### Place a LIMIT order

```bash
python -m bot.cli place --symbol BTCUSDT --side SELL --type LIMIT --qty 0.01 --price 85000
```

### Place a STOP_MARKET order *(bonus)*

```bash
python -m bot.cli place --symbol ETHUSDT --side SELL --type STOP_MARKET --qty 0.1 --price 2800
```

### List open orders

```bash
python -m bot.cli orders --symbol BTCUSDT
```

### Show account balance

```bash
python -m bot.cli account
```

---

## Example Output

```
╔══════════════════════════════════════════════╗
║   🤖  Binance Futures Testnet Trading Bot    ║
╚══════════════════════════════════════════════╝

────────────────────────────────────────────────────
  📋  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.01
────────────────────────────────────────────────────

────────────────────────────────────────────────────
  ✅  ORDER RESPONSE
────────────────────────────────────────────────────
  Order ID   : 4963823
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Status     : FILLED
  Orig Qty   : 0.01
  Exec Qty   : 0.01
  Avg Price  : 83612.4
────────────────────────────────────────────────────

  🚀  SUCCESS — Order 4963823 placed (FILLED)
```

---

## Logging

Logs are written to `logs/trading_bot.log` (rotating, 5 MB × 3 backups).

Each entry includes:
- Timestamp
- Level (`DEBUG` / `INFO` / `WARNING` / `ERROR`)
- Module name
- Human-readable message

API signatures are **always redacted** in logs (`***`).

---

## Assumptions

- Testnet base URL: `https://testnet.binancefuture.com`
- All orders use `BOTH` position side (one-way mode)
- LIMIT orders default to `timeInForce=GTC`
- Quantity precision must match the symbol's `stepSize` on the testnet exchange (e.g., 0.001 for BTCUSDT)
- Credentials are supplied via environment variables (not hardcoded)
