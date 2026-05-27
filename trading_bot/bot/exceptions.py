class TradingBotError(Exception):
    """Base exception for user-facing trading bot failures."""


class ConfigurationError(TradingBotError):
    """Raised when required configuration is missing or invalid."""


class ValidationError(TradingBotError):
    """Raised when CLI input fails validation."""


class BinanceAPIError(TradingBotError):
    """Raised when Binance returns an error response."""

