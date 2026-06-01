from pathlib import Path
import sys
from unittest.mock import patch


BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
for path in (PROJECT_ROOT, BACKEND_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from app.backtest.data_loader import load_history


def test_load_history_filters_sorts_and_skips_bad_rows():
    rows = [
        {"date": "2024-01-03", "open": "12", "high": "13", "low": "11", "close": "12.5", "volume": "300"},
        {"date": "2024-01-01", "open": "10", "high": "11", "low": "9", "close": "10.5", "volume": "100"},
        {"date": "2023-12-29", "open": "9", "high": "10", "low": "8", "close": "9.5", "volume": "90"},
        {"date": "2024-01-02", "open": "bad", "high": "12", "low": "10", "close": "11", "volume": "200"},
    ]

    with patch("app.backtest.data_loader.legacy_server.tencent_history", return_value=rows) as history:
        bars = load_history("600519", "CN", "2024-01-01", "2024-01-03")

    assert [bar.date for bar in bars] == ["2024-01-01", "2024-01-03"]
    assert bars[0].open == 10
    assert bars[1].close == 12.5
    history.assert_called_once_with("600519", "CN")
