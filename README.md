# Binance Futures Testnet Trading Bot

Small Python CLI application for placing `MARKET` and `LIMIT` orders on Binance USDT-M Futures Testnet.

## Setup

1. Create and activate a Python 3 virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create Binance Futures Testnet API credentials at the Binance Futures Testnet site.
4. Set credentials in your shell:

```bash
$env:BINANCE_API_KEY="your_testnet_key"
$env:BINANCE_API_SECRET="your_testnet_secret"
```

The app uses this base URL by default:

```text
https://testnet.binancefuture.com
```

## Run Examples

Validate a market order without sending it:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run
```

Place a market order:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Place a limit order:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000
```

Write logs to a custom file:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-file logs/market_order.log
```

## Output

The CLI prints:

- order request summary
- order response details: `orderId`, `status`, `executedQty`, `avgPrice` when available
- success or failure message

## Logging

API requests, API responses, validation failures, network failures, and Binance API errors are logged to:

```text
logs/trading_bot.log
```

To produce the required deliverable logs, run one successful `MARKET` order and one successful `LIMIT` order with separate log files:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-file logs/market_order.log
python -m trading_bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000 --log-file logs/limit_order.log
```

## Assumptions

- This project targets Binance USDT-M Futures Testnet only.
- `LIMIT` orders use `timeInForce=GTC`.
- Quantity and price precision must be valid for the selected symbol. Binance will reject invalid precision with a clear API error.
- API credentials are read from environment variables unless `--api-key` and `--api-secret` are provided.

