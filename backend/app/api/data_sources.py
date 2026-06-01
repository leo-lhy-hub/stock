import os
from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, Query, status

from .. import zhitu_client


router = APIRouter(prefix="/api/data-sources", tags=["data-sources"])


def checked_at() -> str:
    return datetime.now(UTC).isoformat()


def token_configured() -> bool:
    return bool(os.environ.get("ZHITU_TOKEN", "").strip())


@router.get("/zhitu/status")
def zhitu_status():
    if not token_configured():
        return {
            "source": "zhitu",
            "configured": False,
            "reachable": False,
            "message": "zhitu_token_missing",
            "checkedAt": checked_at(),
        }

    try:
        zhitu_client.ZhituClient.from_env().get_hs_stock_list()
    except zhitu_client.ZhituClientError as exc:
        return {
            "source": "zhitu",
            "configured": True,
            "reachable": False,
            "message": str(exc),
            "checkedAt": checked_at(),
        }

    return {
        "source": "zhitu",
        "configured": True,
        "reachable": True,
        "message": "ok",
        "checkedAt": checked_at(),
    }


@router.get("/zhitu/hs/stocks")
def zhitu_hs_stocks(
    q: str = Query(default=""),
    limit: int = Query(default=50, ge=1),
):
    if not token_configured():
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="zhitu_token_missing")

    query = q.strip().lower()
    try:
        stocks = zhitu_client.ZhituClient.from_env().get_hs_stock_list()
    except zhitu_client.ZhituClientError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    if query:
        stocks = [
            stock
            for stock in stocks
            if query in stock["symbol"].lower()
            or query in stock["name"].lower()
            or query in stock["exchange"].lower()
        ]

    capped_limit = min(limit, 200)
    total = len(stocks)
    return {
        "source": "zhitu",
        "total": total,
        "results": stocks[:capped_limit],
        "truncated": total > capped_limit,
    }
