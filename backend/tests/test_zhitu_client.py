import json
from pathlib import Path
import sys

import pytest

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import zhitu_client


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


def test_requires_zhitu_token(monkeypatch):
    monkeypatch.delenv("ZHITU_TOKEN", raising=False)

    with pytest.raises(zhitu_client.ZhituConfigurationError) as exc:
        zhitu_client.ZhituClient.from_env()

    assert "ZHITU_TOKEN" in str(exc.value)


def test_fetches_hs_realtime_quote_with_token_and_timeout(monkeypatch):
    monkeypatch.setenv("ZHITU_TOKEN", "secret-token")
    calls = []

    def fake_urlopen(request, timeout):
        calls.append((request.full_url, timeout))
        return FakeResponse(
            {
                "p": 11.64,
                "o": 11.69,
                "h": 11.71,
                "l": 11.55,
                "yc": 11.66,
                "pc": -0.17,
                "ud": -0.02,
                "v": 973969,
                "cje": 1131033823.93,
                "sz": 225884887825.0,
                "t": "2025-02-21 15:29:05",
            }
        )

    client = zhitu_client.ZhituClient.from_env(timeout=7, urlopen=fake_urlopen)

    quote = client.get_hs_realtime_quote("000001")

    assert calls == [("https://api.zhituapi.com/hs/real/ssjy/000001?token=secret-token", 7)]
    assert quote["symbol"] == "000001"
    assert quote["market"] == "CN"
    assert quote["exchange"] == "SZSE"
    assert quote["source"] == "zhitu"
    assert quote["price"] == 11.64
    assert quote["changePercent"] == -0.17
    assert quote["changeAmount"] == -0.02
    assert quote["volumeHands"] == 973969
    assert quote["volume"] == 97396900
    assert quote["turnover"] == 1131033823.93
    assert quote["marketCap"] == 225884887825.0
    assert quote["updatedAt"] == "2025-02-21 15:29:05"
    assert quote["raw"]["p"] == 11.64


def test_fetches_and_normalizes_hs_stock_list(monkeypatch):
    monkeypatch.setenv("ZHITU_TOKEN", "secret-token")
    calls = []

    def fake_urlopen(request, timeout):
        calls.append((request.full_url, timeout))
        return FakeResponse(
            [
                {"dm": "688411", "mc": "N海博", "jys": "sh"},
                {"dm": "000001", "mc": "平安银行", "jys": "sz"},
            ]
        )

    client = zhitu_client.ZhituClient.from_env(timeout=9, urlopen=fake_urlopen)

    stocks = client.get_hs_stock_list()

    assert calls == [("https://api.zhituapi.com/hs/list/all?token=secret-token", 9)]
    assert stocks == [
        {
            "symbol": "688411",
            "name": "N海博",
            "market": "CN",
            "exchange": "SSE",
            "source": "zhitu",
            "raw": {"dm": "688411", "mc": "N海博", "jys": "sh"},
        },
        {
            "symbol": "000001",
            "name": "平安银行",
            "market": "CN",
            "exchange": "SZSE",
            "source": "zhitu",
            "raw": {"dm": "000001", "mc": "平安银行", "jys": "sz"},
        },
    ]


def test_request_errors_are_wrapped(monkeypatch):
    monkeypatch.setenv("ZHITU_TOKEN", "secret-token")

    def broken_urlopen(request, timeout):
        raise TimeoutError("too slow")

    client = zhitu_client.ZhituClient.from_env(urlopen=broken_urlopen)

    with pytest.raises(zhitu_client.ZhituRequestError) as exc:
        client.get_hs_realtime_quote("000001")

    assert "too slow" in str(exc.value)


def test_provider_error_payload_is_wrapped(monkeypatch):
    monkeypatch.setenv("ZHITU_TOKEN", "secret-token")

    def fake_urlopen(request, timeout):
        return FakeResponse({"code": 401, "msg": "token invalid"})

    client = zhitu_client.ZhituClient.from_env(urlopen=fake_urlopen)

    with pytest.raises(zhitu_client.ZhituRequestError) as exc:
        client.get_hs_realtime_quote("000001")

    assert "token invalid" in str(exc.value)
