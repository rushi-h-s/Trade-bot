## Simplified Binance Futures Trading Bot

This project provides a reusable Python CLI for placing Binance USDT-M Futures orders on the official testnet.  
It wraps the official `python-binance` SDK in a `BasicBot` helper that validates user input, logs every API interaction, and exposes simple commands for market, limit, and stop-limit orders.

### Features
- Connects to Binance Futures Testnet (`https://testnet.binancefuture.com`)
- Places `MARKET`, `LIMIT`, and `STOP_LIMIT` (bonus) orders for both buy/sell sides
- Validates CLI input (quantity, price combos, symbol availability, etc.)
- Structured logging of requests, responses, and errors to `logs/trading_bot.log`
- Clear console output of execution status

### Requirements
```
python >= 3.10
python-binance >= 1.0.19
```

Install dependencies:
```
pip install -r requirements.txt
```

### Usage
1. Create a Binance Futures **Testnet** account and API keys.
2. Run the CLI:
```
python run_bot.py \
  --api-key <KEY> \
  --api-secret <SECRET> \
  --symbol BTCUSDT \
  --side BUY \
  --order-type LIMIT \
  --quantity 0.001 \
  --price 35000 \
  --time-in-force GTC
```

Optional parameters:
- `--order-type STOP_LIMIT --stop-price 34000 --price 33900`
- `--reduce-only`
- `--recv-window 5000`
- `--no-testnet` (connects to live futures; default is testnet)
- `--log-dir custom_logs`

### Logs
All API requests, responses, and errors are persisted under `logs/trading_bot.log`.  
Attach this file along with your resume when emailing the assignment as instructed.

### Submission Reminder
Send your resume, completed assignment (GitHub/portfolio/blog/etc.), and the log files to:
- `saami@bajarangs.com`
- `nagasai@bajarangs.com`
- `chetan@bajarangs.com`

CC `sonika@primetrade.ai` with the subject line **"Junior Python Developer - Crypto Trading Bot"**.

### Next Steps
- Extend `BasicBot` with TWAP/Grid logic
- Build a richer TUI/GUI frontend around the `BasicBot` class
- Add unit tests that mock `python-binance` responses

