import hashlib
import hmac
import logging
import os
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests


class BinanceClientError(Exception):
    """Base error for Binance client."""


class BinanceAPIError(BinanceClientError):
    """Raised when Binance returns a non-2xx response."""

    def __init__(self, message: str, status_code: int, payload: Optional[dict] = None):
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload or {}


class BinanceRequestError(BinanceClientError):
    """Raised for request/network failures."""


class BinanceFuturesClient:
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://testnet.binancefuture.com",
        timeout: int = 15,
        logger: Optional[logging.Logger] = None,
    ):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.logger = logger or logging.getLogger("trading_bot")
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    @classmethod
    def from_env(cls, logger: Optional[logging.Logger] = None) -> "BinanceFuturesClient":
        api_key = (os.getenv("BINANCE_API_KEY") or os.getenv("API_KEY") or "").strip()
        api_secret = (os.getenv("BINANCE_API_SECRET") or os.getenv("API_SECRET") or "").strip()
        if not api_key or not api_secret:
            raise BinanceClientError(
                "Missing API credentials. Set BINANCE_API_KEY/BINANCE_API_SECRET "
                "(or API_KEY/API_SECRET) in .env."
            )
        return cls(api_key=api_key, api_secret=api_secret, logger=logger)

    def _sign(self, params: Dict[str, Any]) -> str:
        query = urlencode(params, doseq=True)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False,
    ) -> Dict[str, Any]:
        params = params or {}
        url = f"{self.base_url}{path}"

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params.setdefault("recvWindow", 5000)
            params["signature"] = self._sign(params)

        self.logger.info("API request | method=%s | path=%s | params=%s", method, path, params)

        try:
            response = self.session.request(
                method=method.upper(),
                url=url,
                params=params,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            self.logger.exception("Network failure while calling Binance API")
            raise BinanceRequestError(f"Network/request failure: {exc}") from exc

        raw_text = response.text[:1200]
        self.logger.info(
            "API response | status_code=%s | path=%s | body=%s",
            response.status_code,
            path,
            raw_text,
        )

        try:
            payload = response.json()
        except ValueError:
            payload = {"raw": response.text}

        if response.status_code >= 400:
            message = payload.get("msg", "Binance API error")
            self.logger.error(
                "API error | status_code=%s | path=%s | payload=%s",
                response.status_code,
                path,
                payload,
            )
            raise BinanceAPIError(message, response.status_code, payload)

        return payload

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "newOrderRespType": "RESULT",
        }
        if order_type == "LIMIT":
            params["timeInForce"] = "GTC"
            params["price"] = price

        return self._request("POST", "/fapi/v1/order", params=params, signed=True)

    def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        params = {"symbol": symbol, "orderId": order_id}
        return self._request("GET", "/fapi/v1/order", params=params, signed=True)
