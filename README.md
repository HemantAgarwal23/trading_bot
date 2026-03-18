# Simplified Trading Bot (Binance Futures Testnet)

Small Python CLI app to place `MARKET` and `LIMIT` orders on Binance Futures Testnet (USDT-M).

## Features
- Places `BUY` and `SELL` orders.
- Supports `MARKET` and `LIMIT`.
- Validates CLI input before API calls.
- Logs API requests, responses, and errors to file.
- Handles validation, API, and network failures clearly.
- Bonus implemented: enhanced CLI UX with interactive prompt mode.

## Project Structure
```text
trading_bot/
  bot/
    __init__.py
    client.py
    orders.py
    validators.py
    logging_config.py
  cli.py
  .env
  README.md
  requirements.txt
```

## Setup
1. Create and activate a virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Fill `.env` with your Binance Futures Testnet credentials:
   ```env
   BINANCE_API_KEY=your_testnet_key
   BINANCE_API_SECRET=your_testnet_secret
   ```
   Alternate variable names also supported:
   ```env
   API_KEY=your_testnet_key
   API_SECRET=your_testnet_secret
   ```

## Run
Base URL used by the app: `https://testnet.binancefuture.com`

### Example: MARKET order
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Example: LIMIT order
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000
```

### Bonus: Interactive CLI mode
```bash
python cli.py --interactive
```
This mode guides you with prompts and validation messages for each field.

## Output
CLI prints:
- Order request summary
- Order response details (`orderId`, `status`, `executedQty`, `avgPrice` if available)
- Success/failure result

## Logging
- Default log file: `logs/trading_bot.log`
- Contains API request metadata, responses, and error stack traces.

## Assumptions
- This app targets Binance Futures Testnet USDT-M endpoint only.
- `LIMIT` orders use `timeInForce=GTC`.
- `avgPrice` may be unavailable for unfilled orders.

## Submission Evidence
Validated on Binance Futures Testnet with real API credentials.

### MARKET order (success)
Command:
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002
```
Observed output:
```text
Order Response Details
orderId     : 12858929318
status      : FILLED
executedQty : 0.002
avgPrice    : 74129.40000

Result: SUCCESS - order submitted to Binance Futures Testnet.
```

### LIMIT order (success)
Command:
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.002 --price 90000
```
Observed output:
```text
Order Response Details
orderId     : 12858929664
status      : NEW
executedQty : 0.000
avgPrice    : 0.00

Result: SUCCESS - order submitted to Binance Futures Testnet.
```

### Error handling evidence
- When order notional is below Binance minimum (100 USDT), API returns `400` and the app prints a clear error:
  `Result: FAILED - Binance API error (400): Order's notional must be no smaller than 100 ...`
