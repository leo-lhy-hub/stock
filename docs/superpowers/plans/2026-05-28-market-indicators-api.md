# Market Indicators API Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Compute MA, MACD, RSI and Bollinger Band series on the backend and return them with market bars for the frontend.

**Architecture:** Extend the zero-dependency Python detail service with pure indicator-series functions and add an `indicators` object to the existing detail response. Keep browser-local calculations as demo/failure fallback only; for real returned bars, normalize and slice the server series for the existing chart renderers.

**Tech Stack:** Python standard library HTTP service and `unittest`; vanilla JavaScript frontend.

---

### Task 1: Backend Indicator Series

**Files:**
- Create: `backend/test_server.py`
- Modify: `backend/server.py`

- [ ] **Step 1: Write failing tests for series behavior**

Create tests importing `server.py` and asserting that `calculate_indicators([])` returns the complete empty response structure; increasing closes return aligned MA, MACD, RSI and Bollinger series with pre-window `None` values and rounded outputs.

```python
class IndicatorSeriesTests(unittest.TestCase):
    def test_empty_bars_return_all_empty_series(self):
        self.assertEqual(server.calculate_indicators([]), {
            "ma": {"ma5": [], "ma20": []},
            "macd": {"dif": [], "dea": [], "histogram": []},
            "rsi": {"rsi14": []},
            "boll": {"mid": [], "upper": [], "lower": []},
        })

    def test_series_are_aligned_and_populated_after_windows(self):
        bars = [{"close": float(value)} for value in range(1, 31)]
        indicators = server.calculate_indicators(bars)
        self.assertEqual(len(indicators["boll"]["upper"]), len(bars))
        self.assertIsNone(indicators["ma"]["ma20"][18])
        self.assertEqual(indicators["ma"]["ma5"][4], 3.0)
        self.assertEqual(indicators["ma"]["ma20"][19], 10.5)
        self.assertEqual(indicators["rsi"]["rsi14"][14], 100)
        self.assertAlmostEqual(indicators["boll"]["mid"][19], 10.5)
        self.assertGreater(indicators["macd"]["histogram"][-1], 0)
```

- [ ] **Step 2: Run the tests to verify RED**

Run: `python -m unittest backend/test_server.py -v`

Expected: failure because `calculate_indicators` does not yet exist.

- [ ] **Step 3: Implement pure series calculation**

Add `sma_series`, `rsi_series`, `boll_series`, rounding helper and `calculate_indicators` near the existing indicator helpers in `backend/server.py`, using the approved `None` warm-up and four-decimal response contract.

- [ ] **Step 4: Run the tests to verify GREEN**

Run: `python -m unittest backend/test_server.py -v`

Expected: indicator-series tests pass.

### Task 2: Detail API Contract

**Files:**
- Modify: `backend/test_server.py`
- Modify: `backend/server.py`
- Modify: `backend/README.md`
- Modify: `docs/api-integration.md`

- [ ] **Step 1: Write a failing API payload test**

Patch `eastmoney_get`, `tencent_history`, and `augment_with_openai` in a test; call `market_detail` and assert `payload["indicators"]` exists and each sequence has exactly the length of `payload["bars"]`.

- [ ] **Step 2: Run the test to verify RED**

Run: `python -m unittest backend/test_server.py -v`

Expected: failure because detail responses have no top-level `indicators`.

- [ ] **Step 3: Add indicators to detail response and document it**

Call `calculate_indicators(bars)` in `market_detail` and expose its result as top-level `indicators`. Document the added response field and formulas in the backend and integration documentation.

- [ ] **Step 4: Run backend tests to verify GREEN**

Run: `python -m unittest backend/test_server.py -v`

Expected: all backend tests pass.

### Task 3: Frontend Consumption

**Files:**
- Modify: `frontend/app.js`
- Modify: `frontend/README.md`
- Modify: `backend/test_server.py`

- [ ] **Step 1: Add a failing frontend wiring guard**

Add a lightweight source-contract test asserting the frontend stores `payload.indicators` and includes a helper that validates aligned server series before real-bar chart rendering.

- [ ] **Step 2: Run tests to verify RED**

Run: `python -m unittest backend/test_server.py -v`

Expected: failure because `app.js` neither stores nor selects server indicator data.

- [ ] **Step 3: Wire service indicators into existing renderers**

Persist `indicators: payload.indicators || null` during detail loading. Add a `chartIndicators(stock, bars, closes)` helper that slices aligned server arrays to the selected visible range and maps Bollinger arrays into `{mid, upper, lower}` entries, falling back to local calculations when server data is missing or mismatched. Use this helper from `renderCharts`.

- [ ] **Step 4: Verify all tests and syntax**

Run: `python -m unittest backend/test_server.py -v`

Run: `node --check frontend/app.js`

Expected: all tests pass and JavaScript syntax check exits successfully.

### Task 4: Endpoint-Level Verification

**Files:**
- Verify: `backend/server.py`
- Verify: `frontend/app.js`
- Verify: `docs/api-integration.md`

- [ ] **Step 1: Exercise the response contract without external network**

Run a Python command using patched data-source helpers to call `market_detail`, serialize the payload, and assert that bars and all metric arrays align.

- [ ] **Step 2: Inspect the final diff and requirement coverage**

Confirm the implementation contains MA, MACD, RSI and Bollinger sequence calculations; `GET /api/stocks/detail` includes them; and the frontend selects server indicators for returned bars.

- [ ] **Step 3: Report verification**

Summarize tests and any remaining operational limitation, notably that live third-party quote reachability depends on the user's network at runtime.
