from datetime import date
from http.client import RemoteDisconnected
from urllib.error import HTTPError, URLError

from .models import Bar

try:
    from backend import server as legacy_server
except ModuleNotFoundError as exc:
    if exc.name != "backend":
        raise
    import server as legacy_server


DATA_SOURCE_ERRORS = (URLError, HTTPError, TimeoutError, ValueError, RemoteDisconnected, ConnectionError)


def infer_market(symbol: str, requested_market: str | None = None) -> str:
    if requested_market and requested_market in legacy_server.MARKET_META:
        return requested_market
    clean = symbol.strip().upper()
    if clean.isdigit() and len(clean) == 6:
        return "CN"
    if clean.isdigit() and len(clean) <= 5:
        return "HK"
    return "US"


def load_history(symbol: str, market: str, start_date: str, end_date: str) -> list[Bar]:
    clean_symbol = symbol.strip()
    clean_market = infer_market(clean_symbol, market)
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)
    if start > end:
        raise ValueError("date_range_invalid")

    rows = legacy_server.tencent_history(clean_symbol, clean_market)
    bars = []
    for row in rows:
        try:
            row_date = date.fromisoformat(str(row["date"]))
            if not start <= row_date <= end:
                continue
            bars.append(
                Bar(
                    date=row_date.isoformat(),
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    volume=float(row.get("volume", 0)),
                )
            )
        except (KeyError, TypeError, ValueError):
            continue
    return sorted(bars, key=lambda item: item.date)


def load_benchmark_history(symbol: str | None, start_date: str, end_date: str) -> list[Bar]:
    if not symbol:
        return []
    market = infer_market(symbol)
    return load_history(symbol, market, start_date, end_date)


def get_stock_name(symbol: str, market: str) -> str:
    try:
        results = legacy_server.search_stocks(symbol, market)
    except DATA_SOURCE_ERRORS:
        return symbol
    for item in results:
        if str(item.get("symbol", "")).upper() == symbol.upper():
            return item.get("name") or symbol
    return results[0].get("name", symbol) if results else symbol
