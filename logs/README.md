# Logs

Runtime logs are written here by default.

Generate deliverable logs with:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-file logs/market_order.log
python -m trading_bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000 --log-file logs/limit_order.log
```
