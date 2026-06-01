import sys
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch


BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import server


class IndicatorSeriesTests(unittest.TestCase):
    def test_empty_bars_return_all_empty_series(self):
        self.assertEqual(
            server.calculate_indicators([]),
            {
                "ma": {"ma5": [], "ma20": []},
                "macd": {"dif": [], "dea": [], "histogram": []},
                "rsi": {"rsi14": []},
                "boll": {"mid": [], "upper": [], "lower": []},
            },
        )

    def test_series_are_aligned_and_populated_after_windows(self):
        bars = [{"close": float(value)} for value in range(1, 31)]

        indicators = server.calculate_indicators(bars)

        for group in indicators.values():
            for series in group.values():
                self.assertEqual(len(series), len(bars))
        self.assertIsNone(indicators["ma"]["ma5"][3])
        self.assertEqual(indicators["ma"]["ma5"][4], 3.0)
        self.assertIsNone(indicators["ma"]["ma20"][18])
        self.assertEqual(indicators["ma"]["ma20"][19], 10.5)
        self.assertIsNone(indicators["rsi"]["rsi14"][13])
        self.assertEqual(indicators["rsi"]["rsi14"][14], 100)
        self.assertEqual(indicators["boll"]["mid"][19], 10.5)
        self.assertEqual(indicators["boll"]["upper"][19], 22.0326)
        self.assertEqual(indicators["boll"]["lower"][19], -1.0326)
        self.assertEqual(indicators["macd"]["dif"][0], 0.0)
        self.assertEqual(indicators["macd"]["dea"][0], 0.0)
        self.assertGreater(indicators["macd"]["histogram"][-1], 0)


class MarketDetailTests(unittest.TestCase):
    def test_market_detail_returns_indicator_series_aligned_to_bars(self):
        bars = [
            {
                "date": f"2026-05-{day:02d}",
                "open": float(day),
                "close": float(day),
                "high": float(day) + 1,
                "low": float(day) - 1,
                "volume": 1000 + day,
            }
            for day in range(1, 31)
        ]
        quote_response = {
            "data": {
                "diff": [
                    {
                        "f2": "30",
                        "f3": "1.2",
                        "f5": "2000",
                        "f12": "600519",
                        "f14": "贵州茅台",
                        "f20": "100000000",
                        "f62": "3000000",
                        "f184": "4.2",
                        "f66": "1000000",
                        "f69": "1.4",
                        "f72": "800000",
                        "f75": "1.1",
                        "f78": "400000",
                        "f84": "-200000",
                    }
                ]
            }
        }

        with (
            patch.object(server, "eastmoney_get", return_value=quote_response),
            patch.object(server, "tencent_history", return_value=bars),
            patch.object(server, "augment_with_openai", side_effect=lambda analysis, stock: analysis),
        ):
            payload = server.market_detail("600519", "CN", "1.600519")

        self.assertEqual(len(payload["bars"]), len(bars))
        self.assertIn("indicators", payload)
        for group in payload["indicators"].values():
            for series in group.values():
                self.assertEqual(len(series), len(payload["bars"]))
        self.assertEqual(payload["indicators"]["ma"]["ma5"][-1], 28.0)
        self.assertEqual(payload["indicators"]["boll"]["mid"][19], 10.5)


class FrontendIndicatorWiringTests(unittest.TestCase):
    def test_frontend_stores_and_prefers_aligned_server_indicators(self):
        app_js = (BACKEND_DIR.parent / "frontend" / "app.js").read_text(encoding="utf-8")

        self.assertIn("indicators: payload.indicators || null", app_js)
        self.assertIn("function hasAlignedServerIndicators", app_js)
        self.assertIn("function chartIndicators", app_js)
        self.assertIn("hasAlignedServerIndicators(stock.indicators, bars.length)", app_js)
        self.assertIn("stock.indicators.ma.ma5.slice", app_js)


class FrontendAssetTests(unittest.TestCase):
    def test_index_title_closes_before_stylesheet_and_scripts(self):
        html = (BACKEND_DIR.parent / "frontend" / "index.html").read_text(encoding="utf-8")

        self.assertIn("</title>", html)
        self.assertLess(html.index("</title>"), html.index('<link rel="stylesheet"'))

    def test_app_javascript_is_syntax_valid(self):
        app_js = (BACKEND_DIR.parent / "frontend" / "app.js").read_bytes()

        result = subprocess.run(
            ["node", "--check"],
            input=app_js,
            capture_output=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", errors="replace"))

    def test_search_results_still_respect_selected_market(self):
        app_js = (BACKEND_DIR.parent / "frontend" / "app.js").read_text(encoding="utf-8")

        self.assertIn('const inMarket = selectedMarket === "all" || stock.market === selectedMarket;', app_js)
        self.assertNotIn('const inMarket = hasQuery || selectedMarket === "all" || stock.market === selectedMarket;', app_js)

    def test_data_source_panel_assets_exist(self):
        html = (BACKEND_DIR.parent / "frontend" / "index.html").read_text(encoding="utf-8")
        app_js = (BACKEND_DIR.parent / "frontend" / "app.js").read_text(encoding="utf-8")

        self.assertIn('id="dataSourcePanel"', html)
        self.assertIn('id="zhituStatus"', html)
        self.assertIn('id="zhituStockSearch"', html)
        self.assertIn('id="zhituStockResults"', html)
        self.assertIn('/api/data-sources/zhitu/status', app_js)
        self.assertIn('/api/data-sources/zhitu/hs/stocks', app_js)
        self.assertNotIn('api.zhituapi.com', app_js)

    def test_backtest_panel_assets_exist(self):
        html = (BACKEND_DIR.parent / "frontend" / "index.html").read_text(encoding="utf-8")
        app_js = (BACKEND_DIR.parent / "frontend" / "app.js").read_text(encoding="utf-8")

        self.assertIn('id="backtestPanel"', html)
        self.assertIn('id="backtestForm"', html)
        self.assertIn('id="backtestEquityChart"', html)
        self.assertIn('id="backtestDrawdownChart"', html)
        self.assertIn('id="backtestTrades"', html)
        self.assertIn('id="backtestPositions"', html)
        self.assertIn('/api/backtest/run', app_js)
        self.assertIn('fetch(`${API_BASE}/api/backtest/run`', app_js)
        self.assertIn('el.backtestForm.addEventListener("submit", runBacktest);', app_js)


if __name__ == "__main__":
    unittest.main()
