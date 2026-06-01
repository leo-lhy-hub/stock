import json
import os
import re
from http.client import RemoteDisconnected
from json import JSONDecodeError
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen as default_urlopen


ZHITU_BASE_URL = "https://api.zhituapi.com"


class ZhituClientError(Exception):
    pass


class ZhituConfigurationError(ZhituClientError):
    pass


class ZhituRequestError(ZhituClientError):
    pass


UrlOpen = Callable[[Request, int], object]


class ZhituClient:
    def __init__(
        self,
        token: str,
        *,
        base_url: str = ZHITU_BASE_URL,
        timeout: int = 10,
        urlopen: UrlOpen = default_urlopen,
    ):
        clean_token = token.strip()
        if not clean_token:
            raise ZhituConfigurationError("ZHITU_TOKEN is required")
        self.token = clean_token
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.urlopen = urlopen

    @classmethod
    def from_env(
        cls,
        *,
        timeout: int = 10,
        base_url: str = ZHITU_BASE_URL,
        urlopen: UrlOpen = default_urlopen,
    ) -> "ZhituClient":
        return cls(
            os.environ.get("ZHITU_TOKEN", ""),
            timeout=timeout,
            base_url=base_url,
            urlopen=urlopen,
        )

    def get_hs_realtime_quote(self, symbol: str) -> dict:
        clean_symbol = normalize_symbol(symbol)
        payload = self._get_json(f"/hs/real/ssjy/{clean_symbol}")
        return normalize_hs_realtime_quote(clean_symbol, payload)

    def get_hs_stock_list(self) -> list[dict]:
        payload = self._get_json("/hs/list/all")
        if not isinstance(payload, list):
            raise ZhituRequestError("unexpected Zhitu stock list response shape")
        return [normalize_hs_stock_list_item(item) for item in payload if isinstance(item, dict)]

    def _get_json(self, path: str) -> dict | list:
        url = f"{self.base_url}{path}?{urlencode({'token': self.token})}"
        request = Request(
            url,
            headers={
                "User-Agent": "StockT/0.1",
                "Accept": "application/json",
            },
        )
        try:
            with self.urlopen(request, self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, JSONDecodeError, RemoteDisconnected, ConnectionError) as exc:
            raise ZhituRequestError(str(exc)) from exc

        if not isinstance(payload, (dict, list)):
            raise ZhituRequestError("unexpected Zhitu response shape")
        if isinstance(payload, dict) and "p" not in payload and ("msg" in payload or "message" in payload or "error" in payload):
            raise ZhituRequestError(str(payload.get("msg") or payload.get("message") or payload.get("error")))
        return payload


def normalize_symbol(symbol: str) -> str:
    code = re.sub(r"\D", "", symbol)
    if not re.fullmatch(r"\d{6}", code):
        raise ZhituRequestError("invalid_hs_symbol")
    return code


def infer_hs_exchange(symbol: str) -> str:
    return "SSE" if symbol.startswith(("600", "601", "603", "605", "688", "689")) else "SZSE"


def normalize_hs_exchange(value: str, symbol: str = "") -> str:
    exchange = (value or "").strip().lower()
    if exchange in ("sh", "sse"):
        return "SSE"
    if exchange in ("sz", "szse"):
        return "SZSE"
    return infer_hs_exchange(symbol)


def safe_float(value, default=0.0) -> float:
    try:
        return float(value) if value not in (None, "", "-") else default
    except (TypeError, ValueError):
        return default


def safe_int(value, default=0) -> int:
    try:
        return int(float(value)) if value not in (None, "", "-") else default
    except (TypeError, ValueError):
        return default


def normalize_hs_realtime_quote(symbol: str, payload: dict) -> dict:
    volume_hands = safe_int(payload.get("v"))
    return {
        "symbol": symbol,
        "market": "CN",
        "exchange": infer_hs_exchange(symbol),
        "currency": "CNY",
        "price": safe_float(payload.get("p")),
        "open": safe_float(payload.get("o")),
        "high": safe_float(payload.get("h")),
        "low": safe_float(payload.get("l")),
        "previousClose": safe_float(payload.get("yc")),
        "changePercent": safe_float(payload.get("pc")),
        "changeAmount": safe_float(payload.get("ud")),
        "volume": volume_hands * 100,
        "volumeHands": volume_hands,
        "turnover": safe_float(payload.get("cje")),
        "marketCap": safe_float(payload.get("sz")),
        "updatedAt": payload.get("t") or "",
        "source": "zhitu",
        "raw": payload,
    }


def normalize_hs_stock_list_item(item: dict) -> dict:
    symbol = normalize_symbol(str(item.get("dm", "")))
    return {
        "symbol": symbol,
        "name": str(item.get("mc") or symbol),
        "market": "CN",
        "exchange": normalize_hs_exchange(str(item.get("jys", "")), symbol),
        "source": "zhitu",
        "raw": item,
    }
