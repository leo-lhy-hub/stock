from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from fastapi.testclient import TestClient


BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
for path in (PROJECT_ROOT, BACKEND_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from app.main import app


def test_search_route_returns_legacy_market_results():
    client = TestClient(app)
    result = {
        "symbol": "AAPL",
        "name": "Apple Inc.",
        "market": "US",
        "source": "test-source",
    }

    with patch("app.api.market_data.legacy_server.search_stocks", return_value=[result]) as search:
        response = client.get("/api/stocks/search?q=aapl&market=US")

    assert response.status_code == 200
    assert response.json() == {"results": [result], "source": "test-source"}
    search.assert_called_once_with("aapl", "US")


def test_search_route_returns_empty_payload_for_blank_query():
    client = TestClient(app)

    response = client.get("/api/stocks/search?q=   &market=all")

    assert response.status_code == 200
    assert response.json() == {"results": [], "source": "empty"}


def test_detail_route_returns_legacy_market_detail():
    client = TestClient(app)
    payload = {
        "stock": {"symbol": "600519", "market": "CN"},
        "bars": [],
        "capitalFlow": {},
        "analysis": {},
        "source": "test-source",
    }

    with patch("app.api.market_data.legacy_server.market_detail", return_value=payload) as detail:
        response = client.get("/api/stocks/detail?symbol=600519&market=CN&secid=1.600519")

    assert response.status_code == 200
    assert response.json() == payload
    detail.assert_called_once_with("600519", "CN", "1.600519")


def test_detail_route_validates_symbol_and_market():
    client = TestClient(app)

    missing_symbol = client.get("/api/stocks/detail?market=CN")
    bad_market = client.get("/api/stocks/detail?symbol=AAPL&market=EU")

    assert missing_symbol.status_code == 400
    assert missing_symbol.json()["detail"] == "symbol_required"
    assert bad_market.status_code == 400
    assert bad_market.json()["detail"] == "market_invalid"


def test_cors_allows_frontend_origin():
    client = TestClient(app)

    response = client.options(
        "/api/stocks/search?q=AAPL",
        headers={
            "Origin": "http://127.0.0.1:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "*"


def test_app_imports_when_backend_directory_is_working_directory():
    result = subprocess.run(
        [sys.executable, "-c", "from app.main import app; print(app.title)"],
        cwd=BACKEND_DIR,
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "StockT API" in result.stdout
