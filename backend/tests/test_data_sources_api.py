from pathlib import Path
import sys
from unittest.mock import patch

from fastapi.testclient import TestClient


BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
for path in (PROJECT_ROOT, BACKEND_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from app import zhitu_client
from app.main import app


def test_zhitu_status_reports_missing_token_without_external_call(monkeypatch):
    monkeypatch.delenv("ZHITU_TOKEN", raising=False)
    client = TestClient(app)

    with patch("app.api.data_sources.zhitu_client.ZhituClient.from_env") as from_env:
        response = client.get("/api/data-sources/zhitu/status")

    assert response.status_code == 200
    payload = response.json()
    assert payload["source"] == "zhitu"
    assert payload["configured"] is False
    assert payload["reachable"] is False
    assert payload["message"] == "zhitu_token_missing"
    assert payload["checkedAt"]
    from_env.assert_not_called()


def test_zhitu_status_checks_client_when_token_is_configured(monkeypatch):
    monkeypatch.setenv("ZHITU_TOKEN", "secret-token")
    client = TestClient(app)
    zhitu = type("FakeZhitu", (), {"get_hs_stock_list": lambda self: [{"symbol": "000001"}]})()

    with patch("app.api.data_sources.zhitu_client.ZhituClient.from_env", return_value=zhitu) as from_env:
        response = client.get("/api/data-sources/zhitu/status")

    assert response.status_code == 200
    assert response.json()["source"] == "zhitu"
    assert response.json()["configured"] is True
    assert response.json()["reachable"] is True
    assert response.json()["message"] == "ok"
    from_env.assert_called_once()


def test_zhitu_stock_list_filters_and_limits_results(monkeypatch):
    monkeypatch.setenv("ZHITU_TOKEN", "secret-token")
    client = TestClient(app)
    stocks = [
        {"symbol": "000001", "name": "平安银行", "market": "CN", "exchange": "SZSE", "source": "zhitu", "raw": {}},
        {"symbol": "600519", "name": "贵州茅台", "market": "CN", "exchange": "SSE", "source": "zhitu", "raw": {}},
        {"symbol": "600000", "name": "浦发银行", "market": "CN", "exchange": "SSE", "source": "zhitu", "raw": {}},
    ]
    zhitu = type("FakeZhitu", (), {"get_hs_stock_list": lambda self: stocks})()

    with patch("app.api.data_sources.zhitu_client.ZhituClient.from_env", return_value=zhitu):
        response = client.get("/api/data-sources/zhitu/hs/stocks?q=银行&limit=1")

    assert response.status_code == 200
    assert response.json() == {
        "source": "zhitu",
        "total": 2,
        "results": [stocks[0]],
        "truncated": True,
    }


def test_zhitu_stock_list_caps_limit_and_wraps_errors(monkeypatch):
    monkeypatch.setenv("ZHITU_TOKEN", "secret-token")
    client = TestClient(app)

    class BrokenZhitu:
        def get_hs_stock_list(self):
            raise zhitu_client.ZhituRequestError("upstream timeout")

    with patch("app.api.data_sources.zhitu_client.ZhituClient.from_env", return_value=BrokenZhitu()):
        response = client.get("/api/data-sources/zhitu/hs/stocks?limit=999")

    assert response.status_code == 502
    assert response.json()["detail"] == "upstream timeout"
