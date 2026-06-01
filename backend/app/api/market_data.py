from http.client import RemoteDisconnected
from urllib.error import HTTPError, URLError

from fastapi import APIRouter, HTTPException, Query, status

try:
    from backend import server as legacy_server
except ModuleNotFoundError as exc:
    if exc.name != "backend":
        raise
    import server as legacy_server


router = APIRouter(prefix="/api/stocks", tags=["market-data"])

DATA_SOURCE_ERRORS = (URLError, HTTPError, TimeoutError, ValueError, RemoteDisconnected, ConnectionError)


@router.get("/search")
def search_stocks(q: str = Query(default=""), market: str = Query(default="all")):
    query = q.strip()
    if not query:
        return {"results": [], "source": "empty"}

    try:
        results = legacy_server.search_stocks(query, market)
    except DATA_SOURCE_ERRORS as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{type(exc).__name__}: {exc}",
        ) from exc

    source = results[0].get("source", "Yahoo Finance") if results else "empty"
    return {"results": results, "source": source}


@router.get("/detail")
def stock_detail(
    symbol: str = Query(default=""),
    market: str = Query(default="CN"),
    secid: str = Query(default=""),
):
    clean_symbol = symbol.strip()
    clean_secid = secid.strip()
    if not clean_symbol:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="symbol_required")
    if market not in legacy_server.MARKET_META:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="market_invalid")

    try:
        return legacy_server.market_detail(clean_symbol, market, clean_secid)
    except DATA_SOURCE_ERRORS as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{type(exc).__name__}: {exc}",
        ) from exc
