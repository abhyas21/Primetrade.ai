from __future__ import annotations

import argparse
import os
import sys
from typing import List, Optional

from trading_bot.bot.client import BinanceFuturesClient
from trading_bot.bot.exceptions import (
    BinanceAPIError,
    ConfigurationError,
    TradingBotError,
    ValidationError,
)
from trading_bot.bot.logging_config import configure_logging
from trading_bot.bot.orders import build_order_payload, summarize_response
from trading_bot.bot.validators import validate_order_inputs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET and LIMIT orders on Binance Futures Testnet."
    )
    parser.add_argument("--symbol", required=True, help="Trading symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.001")
    parser.add_argument("--price", help="Required for LIMIT orders")
    parser.add_argument("--api-key", default=os.getenv("BINANCE_API_KEY"), help="API key")
    parser.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_API_SECRET"),
        help="API secret",
    )
    parser.add_argument(
        "--base-url",
        default=os.getenv("BINANCE_BASE_URL", "https://testnet.binancefuture.com"),
        help="Binance Futures Testnet base URL",
    )
    parser.add_argument("--log-file", default="logs/trading_bot.log", help="Log file path")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and print the request without sending it to Binance",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logger = configure_logging(args.log_file)

    try:
        validated = validate_order_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
        payload = build_order_payload(**validated)

        print("Order request summary")
        for key, value in payload.items():
            print(f"  {key}: {value}")

        logger.info(f"Order request summary | {payload}")

        if args.dry_run:
            print("\nDry run complete. No order was submitted.")
            logger.info("Dry run complete; order was not submitted.")
            return 0

        client = BinanceFuturesClient(
            api_key=args.api_key,
            api_secret=args.api_secret,
            base_url=args.base_url,
            logger=logger,
        )
        response = client.create_order(payload)
        summary = summarize_response(response)

        print("\nOrder response details")
        for key, value in summary.items():
            print(f"  {key}: {value}")
        print("\nSuccess: order submitted to Binance Futures Testnet.")
        return 0

    except (ValidationError, ConfigurationError, BinanceAPIError) as exc:
        logger.error(f"Failure | {exc}")
        print(f"Failure: {exc}", file=sys.stderr)
        return 1
    except TradingBotError as exc:
        logger.exception("Unexpected trading bot failure")
        print(f"Failure: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        logger.exception("Unexpected application failure")
        print(f"Unexpected failure: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
