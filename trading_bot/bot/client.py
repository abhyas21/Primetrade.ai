from __future__ import annotations

import hashlib
import hmac
import time
from typing import Any, Dict
from urllib.parse import urlencode

import requests

from .exceptions import BinanceAPIError, ConfigurationError


class BinanceFuturesClient:
    """Small signed REST client for Binance USDT-M Futures Testnet."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://testnet.binancefuture.com",
        timeout: int = 10,
        logger=None,
    ) -> None:
        if not api_key or not api_secret:
            raise ConfigurationError(
                "Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET "
                "or pass --api-key and --api-secret."
            )

        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.logger = logger
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": api_key})

    def create_order(self, params: Dict[str, Any]) -> Dict[str, Any]:
        return self._signed_request("POST", "/fapi/v1/order", params)

    def _signed_request(self, method: str, path: str, params: Dict[str, Any]) -> Dict[str, Any]:
        payload = {
            **params,
            "recvWindow": 5000,
            "timestamp": int(time.time() * 1000),
        }
        query_string = urlencode(payload, doseq=True)
        signature = hmac.new(
            self.api_secret,
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        signed_payload = {**payload, "signature": signature}
        url = f"{self.base_url}{path}"

        self._log("info", "API request", method=method, path=path, params=self._safe_params(payload))

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=signed_payload,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            self._log("error", "Network failure", method=method, path=path, error=str(exc))
            raise BinanceAPIError(f"Network error while calling Binance: {exc}") from exc

        try:
            response_data = response.json()
        except ValueError:
            response_data = {"raw": response.text}

        self._log(
            "info" if response.ok else "error",
            "API response",
            status_code=response.status_code,
            path=path,
            response=response_data,
        )

        if not response.ok:
            message = response_data.get("msg") if isinstance(response_data, dict) else response.text
            code = response_data.get("code") if isinstance(response_data, dict) else response.status_code
            raise BinanceAPIError(f"Binance API error {code}: {message}")

        if not isinstance(response_data, dict):
            raise BinanceAPIError("Unexpected Binance response format.")
        return response_data

    def _safe_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        return {key: value for key, value in params.items() if key != "signature"}

    def _log(self, level: str, message: str, **fields: Any) -> None:
        if self.logger:
            getattr(self.logger, level)(f"{message} | {fields}")
