from pathlib import Path
import sys
from unittest.mock import patch

from fastapi.testclient import TestClient


BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
for path in (PROJECT_ROOT, BACKEND_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from app.main import app
from app.backtest.models import Bar


def make_bar(index, close, open_price=None):
    value = float(close)
    return Bar(
        date=f"2024-01-{index:02d}",
        open=float(open_price if open_price is not None else value),
        high=value + 1,
        low=max(0.01, value - 1),
        close=value,
        volume=1000,
    )


def api_payload(**overrides):
    payload = {
        "symbol": "600519",
        "market": "CN",
        "startDate": "2024-01-01",
        "endDate": "2024-01-07",
        "strategyType": "moving_average",
        "shortWindow": 2,
        "longWindow": 3,
        "initialCash": 1000,
        "commissionRate": 0,
        "slippageRate": 0,
        "benchmarkSymbol": "000300",
    }
    payload.update(overrides)
    return payload


def test_backtest_run_endpoint_returns_curves_trades_and_positions():
    client = TestClient(app)
    bars = [
        make_bar(1, 10),
        make_bar(2, 9),
        make_bar(3, 8),
        make_bar(4, 13),
        make_bar(5, 14, open_price=20),
        make_bar(6, 7),
        make_bar(7, 6, open_price=8),
    ]

    with (
        patch("app.backtest.api.load_history", return_value=bars) as load_history,
        patch("app.backtest.api.load_benchmark_history", return_value=bars),
        patch("app.backtest.api.get_stock_name", return_value="Kweichow Moutai"),
    ):
        response = client.post("/api/backtest/run", json=api_payload())

    assert response.status_code == 200
    payload = response.json()
    assert payload["source"] == "tencent"
    assert payload["symbol"] == "600519"
    assert payload["name"] == "Kweichow Moutai"
    assert payload["strategy"]["type"] == "moving_average"
    assert payload["summary"]["initialCash"] == 1000
    assert payload["summary"]["sharpeRatio"] == payload["summary"]["sharpe"]
    assert payload["summary"]["benchmarkReturn"] == -0.4
    assert payload["summary"]["totalTrades"] == 2
    assert payload["summary"]["losingTrades"] == 1
    assert len(payload["equityCurve"]) == len(bars)
    assert len(payload["drawdownCurve"]) == len(bars)
    assert len(payload["dailyReturns"]) == len(bars)
    assert len(payload["positions"]) == len(bars)
    assert payload["trades"][0]["signalDate"] == "2024-01-04"
    assert payload["trades"][0]["tradeDate"] == "2024-01-05"
    load_history.assert_called_once_with("600519", "CN", "2024-01-01", "2024-01-07")


def test_backtest_run_endpoint_validates_strategy_type():
    client = TestClient(app)

    response = client.post("/api/backtest/run", json=api_payload(strategyType="grid"))

    assert response.status_code == 400
    assert response.json()["detail"] == "strategy_not_supported"


def test_backtest_run_endpoint_wraps_empty_history():
    client = TestClient(app)

    with patch("app.backtest.api.load_history", return_value=[]):
        response = client.post("/api/backtest/run", json=api_payload())

    assert response.status_code == 400
    assert response.json()["detail"] == "history_data_empty"
