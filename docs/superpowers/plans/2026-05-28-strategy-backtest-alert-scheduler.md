# Strategy Backtest Alert Scheduler Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add persisted custom stock strategies, single-symbol backtests, alert rules, alert events, and scheduler jobs to StockT.

**Architecture:** Extend the current FastAPI + SQLAlchemy backend under `backend/app/` because the current worktree already contains that foundation. Keep `backend/server.py` as the legacy market-data adapter used by `backend/app/api/market_data.py`; place strategy, backtest, alert, and scheduler logic in focused backend modules with tests first. Upgrade the static frontend in `frontend/index.html`, `frontend/app.js`, and `frontend/styles.css` to call the new APIs and display persisted state.

**Tech Stack:** Python 3, FastAPI, SQLAlchemy, SQLite, Pydantic, pytest, FastAPI TestClient, plain JavaScript, HTML, CSS, Canvas.

---

## Current-State Notes

- The approved design document is `docs/superpowers/specs/2026-05-28-strategy-backtest-alert-scheduler-design.md`.
- Current backend application entry point is `backend/app/main.py`; it already registers stock CRUD and market-data routers.
- Current database layer is `backend/app/database.py`; tests override `get_db` with an in-memory SQLite engine.
- Current ORM model file is `backend/app/models.py`; it currently contains `Stock`.
- Current schemas file is `backend/app/schemas.py`; it currently contains stock schemas.
- Current CRUD file is `backend/app/crud.py`; it currently contains stock CRUD helpers.
- Current market detail route calls `backend.server.market_detail`, so new strategy scans, backtests, and alerts can use an injectable market-data function that wraps the same legacy function.
- Existing frontend has runtime-only strategy and alert cards; these must become API-backed and persistent.
- The repository contains many untracked project files. Do not reset or delete them. When committing during execution, stage only files intentionally touched by that task.

## File Structure

- Create `backend/app/analysis/__init__.py`: analysis package marker.
- Create `backend/app/analysis/indicators.py`: deterministic indicators and snapshot helpers.
- Create `backend/app/analysis/strategy_engine.py`: strategy validation and condition matching.
- Create `backend/app/analysis/backtest.py`: single-symbol backtest engine.
- Create `backend/app/analysis/alerts.py`: alert rule validation and trigger evaluation.
- Create `backend/app/services/__init__.py`: services package marker.
- Create `backend/app/services/market_data.py`: injectable wrapper around legacy market detail.
- Create `backend/app/services/research.py`: shared strategy scan, alert scan, and job runner functions used by routes and scheduler.
- Create `backend/app/services/scheduler.py`: background scheduler service and task runners.
- Create `backend/app/api/research.py`: strategies, scans, backtests, alerts, events, and jobs routes.
- Modify `backend/app/models.py`: add strategy, scan, backtest, alert, event, and scheduled job ORM models.
- Modify `backend/app/schemas.py`: add request/response schemas for the research workflow.
- Modify `backend/app/crud.py`: add data-access helpers for the new models.
- Modify `backend/app/main.py`: register the research router and start/stop scheduler in lifespan.
- Create `backend/tests/test_indicators.py`: indicator and snapshot unit tests.
- Create `backend/tests/test_strategy_engine.py`: strategy validation and matching tests.
- Create `backend/tests/test_backtest_engine.py`: backtest engine tests.
- Create `backend/tests/test_alerts_engine.py`: alert engine tests.
- Create `backend/tests/test_research_api.py`: API tests with dependency overrides.
- Create `backend/tests/test_scheduler_service.py`: scheduler service tests.
- Modify `frontend/index.html`: add strategy center, backtest panel, alert/event list, and job list controls.
- Modify `frontend/app.js`: add API client helpers, persisted state loading, submit handlers, and renderers.
- Modify `frontend/styles.css`: add layout and table styles for the new panels.
- Modify `backend/README.md`: document new API groups and scheduler behavior.

## Shared Test Fixtures

Use this fixture shape in backend tests that need bars:

```python
SAMPLE_BARS = [
    {"date": "2026-01-01", "open": 10.0, "high": 10.6, "low": 9.8, "close": 10.0, "volume": 1000},
    {"date": "2026-01-02", "open": 10.1, "high": 10.8, "low": 10.0, "close": 10.4, "volume": 1100},
    {"date": "2026-01-03", "open": 10.5, "high": 11.0, "low": 10.2, "close": 10.8, "volume": 1200},
]
```

For tests requiring enough history, generate 35 bars with:

```python
def make_trending_bars(count=35, start=10.0, step=0.2):
    bars = []
    for index in range(count):
        close = round(start + index * step, 2)
        bars.append(
            {
                "date": f"2026-02-{index + 1:02d}",
                "open": round(close - 0.05, 2),
                "high": round(close + 0.4, 2),
                "low": round(close - 0.4, 2),
                "close": close,
                "volume": 1000 + index * 25,
            }
        )
    return bars
```

## Task 1: Add Deterministic Indicator Helpers

**Files:**
- Create: `backend/app/analysis/__init__.py`
- Create: `backend/app/analysis/indicators.py`
- Test: `backend/tests/test_indicators.py`

- [ ] **Step 1: Write failing indicator tests**

Create `backend/tests/test_indicators.py`:

```python
from app.analysis.indicators import build_indicator_snapshot, calculate_indicator_series, detect_ma_cross


def make_trending_bars(count=35, start=10.0, step=0.2):
    bars = []
    for index in range(count):
        close = round(start + index * step, 2)
        bars.append(
            {
                "date": f"2026-02-{index + 1:02d}",
                "open": round(close - 0.05, 2),
                "high": round(close + 0.4, 2),
                "low": round(close - 0.4, 2),
                "close": close,
                "volume": 1000 + index * 25,
            }
        )
    return bars


def test_indicator_series_aligns_with_bars_and_windows():
    bars = make_trending_bars()

    series = calculate_indicator_series(bars)

    assert len(series["ma5"]) == len(bars)
    assert len(series["ma20"]) == len(bars)
    assert len(series["rsi14"]) == len(bars)
    assert len(series["macd_histogram"]) == len(bars)
    assert len(series["volume_ratio"]) == len(bars)
    assert series["ma5"][3] is None
    assert series["ma5"][4] == 10.4
    assert series["ma20"][18] is None
    assert series["ma20"][19] == 11.9
    assert series["rsi14"][13] is None
    assert series["rsi14"][14] == 100
    assert series["volume_ratio"][19] == 1.19


def test_snapshot_exposes_latest_tradeable_values():
    bars = make_trending_bars()

    snapshot = build_indicator_snapshot(bars, {"price": 16.8, "change": 1.4})

    assert snapshot["price"] == 16.8
    assert snapshot["change_pct"] == 1.4
    assert snapshot["ma5"] == 16.4
    assert snapshot["ma20"] == 14.9
    assert snapshot["ma5_above_ma20"] is True
    assert snapshot["rsi14"] == 100
    assert snapshot["macd_histogram"] > 0
    assert snapshot["volume_ratio"] > 1


def test_detect_ma_cross_uses_previous_and_latest_points():
    bars = make_trending_bars(25)
    series = calculate_indicator_series(bars)
    series["ma5"][-2] = 10
    series["ma20"][-2] = 11
    series["ma5"][-1] = 12
    series["ma20"][-1] = 11

    assert detect_ma_cross(series) == "golden"

    series["ma5"][-2] = 12
    series["ma20"][-2] = 11
    series["ma5"][-1] = 10
    series["ma20"][-1] = 11

    assert detect_ma_cross(series) == "death"
```

- [ ] **Step 2: Run the failing indicator tests**

Run: `python -m pytest backend/tests/test_indicators.py -q`

Expected: FAIL with `ModuleNotFoundError: No module named 'app.analysis'`.

- [ ] **Step 3: Create indicator implementation**

Create `backend/app/analysis/__init__.py` as an empty package marker.

Create `backend/app/analysis/indicators.py` with these public functions:

```python
def calculate_indicator_series(bars: list[dict]) -> dict[str, list[float | None]]:
    closes = [float(bar["close"]) for bar in bars]
    volumes = [float(bar.get("volume") or 0) for bar in bars]
    return {
        "ma5": simple_moving_average(closes, 5),
        "ma20": simple_moving_average(closes, 20),
        "rsi14": rsi_series(closes, 14),
        "macd_histogram": macd_histogram(closes),
        "volume_ratio": volume_ratio_series(volumes, 20),
    }


def build_indicator_snapshot(bars: list[dict], quote: dict) -> dict:
    series = calculate_indicator_series(bars)
    latest = bars[-1] if bars else {}
    ma5 = latest_value(series["ma5"])
    ma20 = latest_value(series["ma20"])
    return {
        "price": round(float(quote.get("price") or latest.get("close") or 0), 4),
        "change_pct": round(float(quote.get("change") or quote.get("change_pct") or 0), 4),
        "ma5": ma5,
        "ma20": ma20,
        "ma5_above_ma20": ma5 is not None and ma20 is not None and ma5 > ma20,
        "rsi14": latest_value(series["rsi14"]),
        "macd_histogram": latest_value(series["macd_histogram"]),
        "volume_ratio": latest_value(series["volume_ratio"]),
        "date": latest.get("date"),
    }


def detect_ma_cross(series: dict[str, list[float | None]]) -> str | None:
    ma5 = series.get("ma5", [])
    ma20 = series.get("ma20", [])
    if len(ma5) < 2 or len(ma20) < 2:
        return None
    previous = (ma5[-2], ma20[-2])
    current = (ma5[-1], ma20[-1])
    if any(value is None for value in previous + current):
        return None
    if previous[0] <= previous[1] and current[0] > current[1]:
        return "golden"
    if previous[0] >= previous[1] and current[0] < current[1]:
        return "death"
    return None
```

Also add private helpers `round_or_none`, `simple_moving_average`, `ema_series`, `macd_histogram`, `rsi_series`, `volume_ratio_series`, and `latest_value`. Match rounding in tests: four decimals for MACD, two decimals for RSI and volume ratio, four decimals for prices and moving averages where needed.

- [ ] **Step 4: Run the indicator tests**

Run: `python -m pytest backend/tests/test_indicators.py -q`

Expected: PASS with `3 passed`.

- [ ] **Step 5: Commit Task 1**

Run:

```powershell
git add -- backend/app/analysis/__init__.py backend/app/analysis/indicators.py backend/tests/test_indicators.py
git commit -m "feat: add research indicator helpers"
```

Expected: commit succeeds.

## Task 2: Add Strategy Validation and Matching

**Files:**
- Create: `backend/app/analysis/strategy_engine.py`
- Test: `backend/tests/test_strategy_engine.py`

- [ ] **Step 1: Write failing strategy engine tests**

Create `backend/tests/test_strategy_engine.py`:

```python
import pytest

from app.analysis.strategy_engine import StrategyValidationError, evaluate_strategy, normalize_strategy_config


def test_normalize_strategy_requires_symbols_and_conditions():
    with pytest.raises(StrategyValidationError, match="symbols_required"):
        normalize_strategy_config({"name": "No Symbols", "market": "CN", "symbols": [], "conditions": []})

    with pytest.raises(StrategyValidationError, match="conditions_required"):
        normalize_strategy_config({"name": "No Conditions", "market": "CN", "symbols": ["600519"], "conditions": []})


def test_normalize_strategy_accepts_whitelisted_fields():
    config = normalize_strategy_config(
        {
            "name": "Momentum",
            "market": "CN",
            "symbols": [" 600519 "],
            "conditions": [
                {"field": "change_pct", "operator": "gte", "value": 1},
                {"field": "ma5_above_ma20", "operator": "eq", "value": True},
            ],
            "enabled": True,
        }
    )

    assert config["name"] == "Momentum"
    assert config["symbols"] == ["600519"]
    assert config["conditions"][0]["value"] == 1.0
    assert config["conditions"][1]["value"] is True


def test_evaluate_strategy_matches_all_conditions():
    strategy = normalize_strategy_config(
        {
            "name": "Momentum",
            "market": "CN",
            "symbols": ["600519"],
            "conditions": [
                {"field": "change_pct", "operator": "gte", "value": 1},
                {"field": "rsi14", "operator": "lte", "value": 80},
                {"field": "ma5_above_ma20", "operator": "eq", "value": True},
            ],
        }
    )
    snapshot = {"change_pct": 1.2, "rsi14": 72.5, "ma5_above_ma20": True}

    result = evaluate_strategy(strategy, snapshot)

    assert result["matched"] is True
    assert result["failed_conditions"] == []
    assert len(result["passed_conditions"]) == 3


def test_evaluate_strategy_reports_missing_indicator_as_non_match():
    strategy = normalize_strategy_config(
        {
            "name": "RSI Guard",
            "market": "US",
            "symbols": ["AAPL"],
            "conditions": [{"field": "rsi14", "operator": "lte", "value": 70}],
        }
    )

    result = evaluate_strategy(strategy, {"change_pct": 1.0})

    assert result["matched"] is False
    assert result["failed_conditions"][0]["reason"] == "indicator_unavailable"
```

- [ ] **Step 2: Run the failing strategy tests**

Run: `python -m pytest backend/tests/test_strategy_engine.py -q`

Expected: FAIL with `ModuleNotFoundError: No module named 'app.analysis.strategy_engine'`.

- [ ] **Step 3: Implement strategy engine**

Create `backend/app/analysis/strategy_engine.py` with:

```python
class StrategyValidationError(ValueError):
    pass


ALLOWED_MARKETS = {"all", "CN", "HK", "US"}
FIELD_OPERATORS = {
    "change_pct": {"gte", "lte"},
    "price": {"gte", "lte"},
    "volume_ratio": {"gte", "lte"},
    "rsi14": {"gte", "lte"},
    "macd_histogram": {"gte", "lte"},
    "ma5_above_ma20": {"eq"},
}


def normalize_strategy_config(payload: dict) -> dict:
    name = str(payload.get("name") or "").strip()
    market = str(payload.get("market") or "all").strip().upper()
    market = "all" if market == "ALL" else market
    symbols = [str(symbol).strip().upper() for symbol in payload.get("symbols") or [] if str(symbol).strip()]
    conditions = payload.get("conditions") or []
    enabled = bool(payload.get("enabled", True))
    if not name:
        raise StrategyValidationError("name_required")
    if market not in ALLOWED_MARKETS:
        raise StrategyValidationError("market_invalid")
    if not symbols:
        raise StrategyValidationError("symbols_required")
    if not conditions:
        raise StrategyValidationError("conditions_required")
    return {
        "name": name,
        "market": market,
        "symbols": symbols,
        "conditions": [normalize_condition(condition) for condition in conditions],
        "enabled": enabled,
    }
```

Add `normalize_condition`, `evaluate_condition`, and `evaluate_strategy`. `evaluate_strategy` must return:

```python
{
    "matched": bool,
    "passed_conditions": list[dict],
    "failed_conditions": list[dict],
}
```

When a snapshot value is `None` or missing, add a failed condition with `reason: "indicator_unavailable"`.

- [ ] **Step 4: Run the strategy tests**

Run: `python -m pytest backend/tests/test_strategy_engine.py -q`

Expected: PASS with `4 passed`.

- [ ] **Step 5: Commit Task 2**

Run:

```powershell
git add -- backend/app/analysis/strategy_engine.py backend/tests/test_strategy_engine.py
git commit -m "feat: add custom strategy engine"
```

Expected: commit succeeds.

## Task 3: Add Research Persistence Models, Schemas, and CRUD

**Files:**
- Modify: `backend/app/models.py`
- Modify: `backend/app/schemas.py`
- Modify: `backend/app/crud.py`
- Test: `backend/tests/test_research_api.py`

- [ ] **Step 1: Write failing API persistence tests**

Create the first part of `backend/tests/test_research_api.py`:

```python
from pathlib import Path
import sys

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
for path in (PROJECT_ROOT, BACKEND_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from app.database import Base, get_db
from app.main import app


def make_client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    testing_session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


def create_strategy(client):
    response = client.post(
        "/api/strategies",
        json={
            "name": "Momentum",
            "market": "CN",
            "symbols": ["600519"],
            "conditions": [{"field": "change_pct", "operator": "gte", "value": 1}],
            "enabled": True,
        },
    )
    assert response.status_code == 201
    return response.json()


def test_strategy_crud_persists_json_fields():
    client = make_client()

    strategy = create_strategy(client)

    assert strategy["id"] == 1
    assert strategy["symbols"] == ["600519"]
    assert strategy["conditions"][0]["field"] == "change_pct"

    listed = client.get("/api/strategies")
    assert listed.status_code == 200
    assert listed.json()[0]["name"] == "Momentum"

    updated = client.put(
        "/api/strategies/1",
        json={
            "name": "RSI Pullback",
            "market": "CN",
            "symbols": ["600519"],
            "conditions": [{"field": "rsi14", "operator": "lte", "value": 70}],
            "enabled": False,
        },
    )
    assert updated.status_code == 200
    assert updated.json()["enabled"] is False

    deleted = client.delete("/api/strategies/1")
    assert deleted.status_code == 204
    assert client.get("/api/strategies").json() == []
```

- [ ] **Step 2: Run the failing persistence test**

Run: `python -m pytest backend/tests/test_research_api.py::test_strategy_crud_persists_json_fields -q`

Expected: FAIL with `404 Not Found` for `/api/strategies`.

- [ ] **Step 3: Add ORM models**

Modify `backend/app/models.py` to add:

```python
from sqlalchemy import Boolean, Float, ForeignKey, Text


class Strategy(Base):
    __tablename__ = "strategies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    market = Column(String(16), default="all", nullable=False, index=True)
    symbols_json = Column(Text, nullable=False)
    conditions_json = Column(Text, nullable=False)
    enabled = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)


class StrategyScan(Base):
    __tablename__ = "strategy_scans"

    id = Column(Integer, primary_key=True, index=True)
    strategy_id = Column(Integer, ForeignKey("strategies.id", ondelete="SET NULL"), nullable=True, index=True)
    strategy_snapshot_json = Column(Text, nullable=False)
    run_at = Column(DateTime, default=utc_now, nullable=False)
    status = Column(String(16), nullable=False)
    matches_json = Column(Text, nullable=False)
    message = Column(Text, nullable=False, default="")
```

In the same file also define `BacktestRun`, `AlertRule`, `AlertEvent`, and `ScheduledJob` with the fields from the approved spec. Use `Text` for JSON payloads, `Boolean` for flags, `Float` for numeric strategy/backtest/alert fields, and nullable foreign keys for preserved history.

- [ ] **Step 4: Add schemas**

Modify `backend/app/schemas.py` to add Pydantic models:

```python
class StrategyPayload(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    market: str = "all"
    symbols: list[str] = Field(..., min_length=1)
    conditions: list[dict] = Field(..., min_length=1)
    enabled: bool = True


class StrategyRead(StrategyPayload):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
```

Also add `StrategyScanRead`, `BacktestRequest`, `BacktestRead`, `AlertRulePayload`, `AlertRuleRead`, `AlertEventRead`, `AlertEventUpdate`, `ScheduledJobPayload`, and `ScheduledJobRead`. Response schemas should expose decoded JSON fields as `symbols`, `conditions`, `metrics`, `equity_curve`, `trades`, `snapshot`, and `matches`, not raw JSON strings.

- [ ] **Step 5: Add CRUD helpers**

Modify `backend/app/crud.py` to add JSON helpers:

```python
import json


def dumps_json(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def loads_json(value: str):
    return json.loads(value or "null")
```

Add create/list/get/update/delete helpers for strategies, scans, backtests, alert rules, alert events, and scheduled jobs. Each helper must call `db.commit()` and `db.refresh()` for writes and must update `updated_at = utc_now()` on update helpers.

- [ ] **Step 6: Add research router for strategy CRUD**

Create `backend/app/api/research.py` with an `APIRouter(tags=["research"])`. Add:

```python
@router.post("/api/strategies", response_model=schemas.StrategyRead, status_code=status.HTTP_201_CREATED)
def create_strategy(payload: schemas.StrategyPayload, db: Session = Depends(get_db)):
    config = normalize_strategy_config(payload.model_dump())
    return crud.create_strategy(db, config)
```

Add list, update, and delete routes. Deleting a missing strategy returns `404` with `strategy_not_found`. Deleting a strategy referenced by any enabled `strategy_scan` job returns `409` with `strategy_has_jobs`.

- [ ] **Step 7: Register the research router**

Modify `backend/app/main.py`:

```python
from .api.research import router as research_router

app.include_router(research_router)
```

- [ ] **Step 8: Run the strategy CRUD test**

Run: `python -m pytest backend/tests/test_research_api.py::test_strategy_crud_persists_json_fields -q`

Expected: PASS with `1 passed`.

- [ ] **Step 9: Commit Task 3**

Run:

```powershell
git add -- backend/app/models.py backend/app/schemas.py backend/app/crud.py backend/app/api/research.py backend/app/main.py backend/tests/test_research_api.py
git commit -m "feat: persist research strategies"
```

Expected: commit succeeds.

## Task 4: Add Strategy Scan API

**Files:**
- Create: `backend/app/services/__init__.py`
- Create: `backend/app/services/market_data.py`
- Create: `backend/app/services/research.py`
- Modify: `backend/app/api/research.py`
- Modify: `backend/app/crud.py`
- Test: `backend/tests/test_research_api.py`

- [ ] **Step 1: Add failing scan API test**

Append to `backend/tests/test_research_api.py`:

```python
def test_strategy_scan_uses_market_detail_and_saves_history(monkeypatch):
    client = make_client()
    create_strategy(client)
    payload = {
        "stock": {"symbol": "600519", "market": "CN", "price": 20.0, "change": 2.2},
        "bars": make_trending_bars(),
        "capitalFlow": {},
        "analysis": {},
        "source": "test",
    }

    def fake_market_detail(symbol, market, secid=""):
        assert symbol == "600519"
        assert market == "CN"
        return payload

    monkeypatch.setattr("app.services.research.get_market_detail", fake_market_detail)

    response = client.post("/api/strategies/1/scan")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "success"
    assert body["matches"][0]["symbol"] == "600519"
    assert body["matches"][0]["matched"] is True

    history = client.get("/api/strategy-scans?strategy_id=1")
    assert history.status_code == 200
    assert history.json()[0]["matches"][0]["symbol"] == "600519"
```

Include `make_trending_bars` in the test file using the shared fixture code.

- [ ] **Step 2: Run the failing scan test**

Run: `python -m pytest backend/tests/test_research_api.py::test_strategy_scan_uses_market_detail_and_saves_history -q`

Expected: FAIL with `404 Not Found` or import failure for `get_market_detail`.

- [ ] **Step 3: Add market-data service wrapper**

Create `backend/app/services/__init__.py` as an empty package marker.

Create `backend/app/services/market_data.py`:

```python
from http.client import RemoteDisconnected
from urllib.error import HTTPError, URLError

from backend import server as legacy_server


DATA_SOURCE_ERRORS = (URLError, HTTPError, TimeoutError, ValueError, RemoteDisconnected, ConnectionError)


def get_market_detail(symbol: str, market: str, secid: str = "") -> dict:
    return legacy_server.market_detail(symbol, market, secid)
```

- [ ] **Step 4: Implement strategy scan service**

Create `backend/app/services/research.py` and add:

```python
from app import crud
from app.analysis.indicators import build_indicator_snapshot
from app.analysis.strategy_engine import evaluate_strategy
from app.services.market_data import DATA_SOURCE_ERRORS, get_market_detail


def run_strategy_scan(db, strategy_id: int):
    strategy = crud.get_strategy(db, strategy_id)
    if strategy is None:
        raise LookupError("strategy_not_found")
    config = crud.strategy_to_config(strategy)
    matches = []
    failures = []
    for symbol in config["symbols"]:
        try:
            detail = get_market_detail(symbol, config["market"] if config["market"] != "all" else "CN", "")
            snapshot = build_indicator_snapshot(detail.get("bars") or [], detail.get("stock") or {})
            evaluation = evaluate_strategy(config, snapshot)
            matches.append(
                {
                    "symbol": symbol,
                    "market": detail.get("stock", {}).get("market", config["market"]),
                    "matched": evaluation["matched"],
                    "snapshot": snapshot,
                    "passed_conditions": evaluation["passed_conditions"],
                    "failed_conditions": evaluation["failed_conditions"],
                }
            )
        except DATA_SOURCE_ERRORS as exc:
            failures.append({"symbol": symbol, "error": f"{type(exc).__name__}: {exc}"})
    status_text = "failed" if failures and not any(item["matched"] for item in matches) else "success"
    message = f"{sum(1 for item in matches if item['matched'])} matched, {len(failures)} failed"
    return crud.create_strategy_scan(db, strategy, config, status_text, matches, message)


def run_strategy_scan_for_job(db, strategy_id: int):
    if strategy_id is None:
        raise ValueError("strategy_id_required")
    return run_strategy_scan(db, strategy_id)
```

- [ ] **Step 5: Implement strategy scan route**

In `backend/app/api/research.py`, import `run_strategy_scan` from `app.services.research`. Add route:

```python
@router.post("/api/strategies/{strategy_id}/scan", response_model=schemas.StrategyScanRead)
def run_strategy_scan_route(strategy_id: int, db: Session = Depends(get_db)):
    try:
        return research_service.run_strategy_scan(db, strategy_id)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
```

- [ ] **Step 6: Add strategy scan history route**

Add:

```python
@router.get("/api/strategy-scans", response_model=list[schemas.StrategyScanRead])
def list_strategy_scans(strategy_id: int | None = None, db: Session = Depends(get_db)):
    return crud.list_strategy_scans(db, strategy_id)
```

- [ ] **Step 7: Run the scan API test**

Run: `python -m pytest backend/tests/test_research_api.py::test_strategy_scan_uses_market_detail_and_saves_history -q`

Expected: PASS with `1 passed`.

- [ ] **Step 8: Commit Task 4**

Run:

```powershell
git add -- backend/app/services/__init__.py backend/app/services/market_data.py backend/app/services/research.py backend/app/api/research.py backend/app/crud.py backend/app/schemas.py backend/tests/test_research_api.py
git commit -m "feat: run persisted strategy scans"
```

Expected: commit succeeds.

## Task 5: Add Backtest Engine and API

**Files:**
- Create: `backend/app/analysis/backtest.py`
- Modify: `backend/app/api/research.py`
- Modify: `backend/app/crud.py`
- Test: `backend/tests/test_backtest_engine.py`
- Test: `backend/tests/test_research_api.py`

- [ ] **Step 1: Write failing backtest engine tests**

Create `backend/tests/test_backtest_engine.py`:

```python
import pytest

from app.analysis.backtest import BacktestError, run_backtest
from app.analysis.strategy_engine import normalize_strategy_config


def make_wave_bars():
    closes = [10, 10.5, 11, 11.5, 12, 12.5, 13, 13.5, 14, 14.5, 15, 15.5, 16, 16.5, 17,
              17.5, 18, 18.5, 19, 19.5, 20, 20.5, 21, 20, 19, 18, 17, 16, 15, 14]
    bars = []
    for index, close in enumerate(closes):
        bars.append(
            {
                "date": f"2026-03-{index + 1:02d}",
                "open": float(close),
                "high": float(close) + 0.5,
                "low": float(close) - 0.5,
                "close": float(close),
                "volume": 1000 + index * 10,
            }
        )
    return bars


def test_backtest_rejects_insufficient_history():
    strategy = normalize_strategy_config(
        {"name": "Trend", "market": "CN", "symbols": ["600519"], "conditions": [{"field": "ma5_above_ma20", "operator": "eq", "value": True}]}
    )

    with pytest.raises(BacktestError, match="insufficient_history"):
        run_backtest(strategy, make_wave_bars()[:20], initial_cash=100000, fee_rate=0.001)


def test_backtest_buys_next_open_and_force_closes():
    strategy = normalize_strategy_config(
        {"name": "Trend", "market": "CN", "symbols": ["600519"], "conditions": [{"field": "ma5_above_ma20", "operator": "eq", "value": True}]}
    )

    result = run_backtest(strategy, make_wave_bars(), initial_cash=100000, fee_rate=0.001)

    assert result["metrics"]["trade_count"] >= 1
    assert result["metrics"]["max_drawdown_pct"] >= 0
    assert result["equity_curve"][0]["date"] == "2026-03-01"
    assert result["trades"][0]["buy_date"] > "2026-03-20"
    assert result["trades"][-1]["sell_reason"] in {"signal_exit", "final_close"}
```

- [ ] **Step 2: Run failing backtest engine tests**

Run: `python -m pytest backend/tests/test_backtest_engine.py -q`

Expected: FAIL with `ModuleNotFoundError: No module named 'app.analysis.backtest'`.

- [ ] **Step 3: Implement backtest engine**

Create `backend/app/analysis/backtest.py` with:

```python
class BacktestError(ValueError):
    pass


def run_backtest(strategy: dict, bars: list[dict], initial_cash: float, fee_rate: float) -> dict:
    if len(bars) < 26:
        raise BacktestError("insufficient_history")
    if initial_cash <= 0:
        raise BacktestError("initial_cash_invalid")
    if fee_rate < 0:
        raise BacktestError("fee_rate_invalid")
```

Add a day-by-day loop that:

- evaluates signals on the close of day `index`;
- buys at `bars[index + 1]["open"]` when signal is true and shares are zero;
- sells at `bars[index + 1]["open"]` when signal is false and shares are positive;
- buys integer shares only;
- records buy and sell fees;
- force closes on the final close if shares remain;
- returns `metrics`, `equity_curve`, and `trades`.

Use `build_indicator_snapshot` and `evaluate_strategy` for each signal day. Use these metric formulas:

```python
total_return_pct = round((final_equity / initial_cash - 1) * 100, 4)
annualized_return_pct = round(((final_equity / initial_cash) ** (252 / max(1, len(equity_curve))) - 1) * 100, 4)
max_drawdown_pct = round(max_drawdown * 100, 4)
win_rate_pct = round(winning_trades / trade_count * 100, 4) if trade_count else 0
```

- [ ] **Step 4: Run backtest engine tests**

Run: `python -m pytest backend/tests/test_backtest_engine.py -q`

Expected: PASS with `2 passed`.

- [ ] **Step 5: Add failing backtest API test**

Append to `backend/tests/test_research_api.py`:

```python
def test_backtest_api_saves_metrics_and_trades(monkeypatch):
    client = make_client()
    create_strategy(client)

    def fake_market_detail(symbol, market, secid=""):
        return {
            "stock": {"symbol": symbol, "market": market, "price": 16.0, "change": 1.0},
            "bars": make_trending_bars(35),
            "capitalFlow": {},
            "analysis": {},
            "source": "test",
        }

    monkeypatch.setattr("app.services.research.get_market_detail", fake_market_detail)

    response = client.post(
        "/api/backtests",
        json={"strategy_id": 1, "symbol": "600519", "market": "CN", "initial_cash": 100000, "fee_rate": 0.001},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["symbol"] == "600519"
    assert "total_return_pct" in body["metrics"]
    assert body["equity_curve"]

    detail = client.get(f"/api/backtests/{body['id']}")
    assert detail.status_code == 200
    assert detail.json()["metrics"] == body["metrics"]
```

- [ ] **Step 6: Run failing backtest API test**

Run: `python -m pytest backend/tests/test_research_api.py::test_backtest_api_saves_metrics_and_trades -q`

Expected: FAIL with `404 Not Found` for `/api/backtests`.

- [ ] **Step 7: Implement backtest routes**

In `backend/app/api/research.py`, add:

```python
@router.post("/api/backtests", response_model=schemas.BacktestRead, status_code=status.HTTP_201_CREATED)
def create_backtest(payload: schemas.BacktestRequest, db: Session = Depends(get_db)):
    strategy = require_strategy(db, payload.strategy_id)
    config = crud.strategy_to_config(strategy)
    detail = get_market_detail(payload.symbol, payload.market, "")
    result = run_backtest(config, detail.get("bars") or [], payload.initial_cash, payload.fee_rate)
    return crud.create_backtest_run(db, strategy, config, payload, result)
```

Also add `GET /api/backtests` and `GET /api/backtests/{id}`.

- [ ] **Step 8: Run backtest tests**

Run: `python -m pytest backend/tests/test_backtest_engine.py backend/tests/test_research_api.py::test_backtest_api_saves_metrics_and_trades -q`

Expected: PASS with `3 passed`.

- [ ] **Step 9: Commit Task 5**

Run:

```powershell
git add -- backend/app/analysis/backtest.py backend/app/api/research.py backend/app/crud.py backend/app/schemas.py backend/tests/test_backtest_engine.py backend/tests/test_research_api.py
git commit -m "feat: add strategy backtests"
```

Expected: commit succeeds.

## Task 6: Add Alert Engine and API

**Files:**
- Create: `backend/app/analysis/alerts.py`
- Modify: `backend/app/api/research.py`
- Modify: `backend/app/crud.py`
- Test: `backend/tests/test_alerts_engine.py`
- Test: `backend/tests/test_research_api.py`

- [ ] **Step 1: Write failing alert engine tests**

Create `backend/tests/test_alerts_engine.py`:

```python
from datetime import UTC, datetime, timedelta

from app.analysis.alerts import evaluate_alert_rule, normalize_alert_rule
from app.analysis.indicators import calculate_indicator_series


def test_price_rule_triggers_with_message():
    rule = normalize_alert_rule({"symbol": "AAPL", "market": "US", "rule_type": "price", "operator": "gte", "threshold": 200, "cooldown_minutes": 30})
    event = evaluate_alert_rule(rule, {"price": 210, "change_pct": 1.5}, {}, now=datetime(2026, 5, 28, tzinfo=UTC))

    assert event["triggered"] is True
    assert event["title"] == "AAPL price alert"
    assert "210" in event["message"]


def test_cooldown_suppresses_repeated_event():
    rule = normalize_alert_rule({"symbol": "AAPL", "market": "US", "rule_type": "price", "operator": "gte", "threshold": 200, "cooldown_minutes": 30})
    rule["last_triggered_at"] = datetime(2026, 5, 28, 9, 0, tzinfo=UTC)

    event = evaluate_alert_rule(rule, {"price": 210}, {}, now=datetime(2026, 5, 28, 9, 10, tzinfo=UTC))

    assert event["triggered"] is False
    assert event["reason"] == "cooldown_active"


def test_ma_cross_rule_uses_indicator_series():
    rule = normalize_alert_rule({"symbol": "600519", "market": "CN", "rule_type": "ma_cross", "operator": "golden", "cooldown_minutes": 0})
    series = {"ma5": [10, 12], "ma20": [11, 11]}

    event = evaluate_alert_rule(rule, {"price": 20}, series, now=datetime(2026, 5, 28, tzinfo=UTC))

    assert event["triggered"] is True
    assert "golden" in event["message"]
```

- [ ] **Step 2: Run failing alert engine tests**

Run: `python -m pytest backend/tests/test_alerts_engine.py -q`

Expected: FAIL with `ModuleNotFoundError: No module named 'app.analysis.alerts'`.

- [ ] **Step 3: Implement alert engine**

Create `backend/app/analysis/alerts.py` with:

```python
class AlertValidationError(ValueError):
    pass


RULE_OPERATORS = {
    "price": {"gte", "lte"},
    "change_pct": {"abs_gte"},
    "volume_ratio": {"gte"},
    "rsi14": {"gte", "lte"},
    "ma_cross": {"golden", "death"},
}
```

Add `normalize_alert_rule(payload)` and `evaluate_alert_rule(rule, snapshot, series, now)`. `evaluate_alert_rule` returns a dict with `triggered`, `title`, `message`, `snapshot`, and optional `reason`.

- [ ] **Step 4: Run alert engine tests**

Run: `python -m pytest backend/tests/test_alerts_engine.py -q`

Expected: PASS with `3 passed`.

- [ ] **Step 5: Add failing alert API tests**

Append to `backend/tests/test_research_api.py`:

```python
def test_alert_rule_crud_and_run_records_event(monkeypatch):
    client = make_client()
    created = client.post(
        "/api/alerts",
        json={"symbol": "AAPL", "market": "US", "rule_type": "price", "operator": "gte", "threshold": 200, "cooldown_minutes": 0, "enabled": True},
    )
    assert created.status_code == 201

    def fake_market_detail(symbol, market, secid=""):
        return {
            "stock": {"symbol": symbol, "market": market, "price": 210.0, "change": 1.0},
            "bars": make_trending_bars(),
            "capitalFlow": {},
            "analysis": {},
            "source": "test",
        }

    monkeypatch.setattr("app.services.research.get_market_detail", fake_market_detail)

    run = client.post("/api/alerts/run")
    assert run.status_code == 200
    assert run.json()["created_events"] == 1

    events = client.get("/api/alert-events")
    assert events.status_code == 200
    assert events.json()[0]["title"] == "AAPL price alert"

    acknowledged = client.put(f"/api/alert-events/{events.json()[0]['id']}", json={"acknowledged": True})
    assert acknowledged.status_code == 200
    assert acknowledged.json()["acknowledged"] is True
```

- [ ] **Step 6: Run failing alert API test**

Run: `python -m pytest backend/tests/test_research_api.py::test_alert_rule_crud_and_run_records_event -q`

Expected: FAIL with `404 Not Found` for `/api/alerts`.

- [ ] **Step 7: Implement alert service and routes**

In `backend/app/services/research.py`, add `run_alert_scan(db)` that iterates enabled rules, gets market detail, builds a snapshot and indicator series, evaluates the rule, persists events, updates `last_triggered_at`, and returns:

```json
{"checked_rules": 1, "created_events": 1, "failures": []}
```

In `backend/app/api/research.py`, add routes:

- `GET /api/alerts`
- `POST /api/alerts`
- `PUT /api/alerts/{alert_id}`
- `DELETE /api/alerts/{alert_id}`
- `POST /api/alerts/run`
- `GET /api/alert-events`
- `PUT /api/alert-events/{event_id}`

`POST /api/alerts/run` must call `research_service.run_alert_scan(db)` and return its summary.

- [ ] **Step 8: Run alert tests**

Run: `python -m pytest backend/tests/test_alerts_engine.py backend/tests/test_research_api.py::test_alert_rule_crud_and_run_records_event -q`

Expected: PASS with `4 passed`.

- [ ] **Step 9: Commit Task 6**

Run:

```powershell
git add -- backend/app/analysis/alerts.py backend/app/services/research.py backend/app/api/research.py backend/app/crud.py backend/app/schemas.py backend/tests/test_alerts_engine.py backend/tests/test_research_api.py
git commit -m "feat: add persisted alert rules"
```

Expected: commit succeeds.

## Task 7: Add Scheduler Service and Job API

**Files:**
- Create: `backend/app/services/scheduler.py`
- Modify: `backend/app/main.py`
- Modify: `backend/app/api/research.py`
- Modify: `backend/app/crud.py`
- Test: `backend/tests/test_scheduler_service.py`
- Test: `backend/tests/test_research_api.py`

- [ ] **Step 1: Write failing scheduler service tests**

Create `backend/tests/test_scheduler_service.py`:

```python
from datetime import UTC, datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import crud, schemas
from app.database import Base
from app.services.scheduler import SchedulerService


def make_db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)()


def test_scheduler_runs_due_enabled_job_and_updates_status():
    db = make_db()
    job = crud.create_scheduled_job(
        db,
        {
            "name": "Alerts",
            "job_type": "alert_scan",
            "strategy_id": None,
            "interval_minutes": 5,
            "enabled": True,
        },
    )
    job.next_run_at = datetime(2026, 5, 28, 9, 0, tzinfo=UTC)
    db.commit()
    calls = []

    service = SchedulerService(lambda: db, alert_runner=lambda session: calls.append("alert") or {"created_events": 0}, strategy_runner=lambda session, strategy_id: {})

    service.run_due_jobs(now=datetime(2026, 5, 28, 9, 1, tzinfo=UTC))

    db.refresh(job)
    assert calls == ["alert"]
    assert job.last_status == "success"
    assert job.next_run_at > datetime(2026, 5, 28, 9, 1, tzinfo=UTC)


def test_scheduler_records_failure_without_disabling_job():
    db = make_db()
    job = crud.create_scheduled_job(
        db,
        {
            "name": "Alerts",
            "job_type": "alert_scan",
            "strategy_id": None,
            "interval_minutes": 5,
            "enabled": True,
        },
    )
    job.next_run_at = datetime(2026, 5, 28, 9, 0, tzinfo=UTC)
    db.commit()

    def failing_runner(session):
        raise RuntimeError("network down")

    service = SchedulerService(lambda: db, alert_runner=failing_runner, strategy_runner=lambda session, strategy_id: {})
    service.run_due_jobs(now=datetime(2026, 5, 28, 9, 1, tzinfo=UTC))

    db.refresh(job)
    assert job.enabled is True
    assert job.last_status == "failed"
    assert "network down" in job.last_message
```

- [ ] **Step 2: Run failing scheduler tests**

Run: `python -m pytest backend/tests/test_scheduler_service.py -q`

Expected: FAIL with `ModuleNotFoundError: No module named 'app.services.scheduler'`.

- [ ] **Step 3: Implement scheduler service**

Create `backend/app/services/scheduler.py`:

```python
from datetime import UTC, datetime, timedelta
import threading
import time


class SchedulerService:
    def __init__(self, session_factory, alert_runner, strategy_runner, poll_seconds=10):
        self.session_factory = session_factory
        self.alert_runner = alert_runner
        self.strategy_runner = strategy_runner
        self.poll_seconds = poll_seconds
        self._stop_event = threading.Event()
        self._thread = None
```

Add `start`, `stop`, `_loop`, `run_due_jobs`, and `run_job`. `run_due_jobs` queries due enabled jobs through CRUD, executes by `job_type`, catches exceptions, writes `last_status`, `last_message`, `last_run_at`, and `next_run_at = now + interval`.

- [ ] **Step 4: Run scheduler service tests**

Run: `python -m pytest backend/tests/test_scheduler_service.py -q`

Expected: PASS with `2 passed`.

- [ ] **Step 5: Add failing job API test**

Append to `backend/tests/test_research_api.py`:

```python
def test_job_crud_and_manual_run(monkeypatch):
    client = make_client()
    created = client.post(
        "/api/jobs",
        json={"name": "Alert scan", "job_type": "alert_scan", "interval_minutes": 5, "enabled": True},
    )
    assert created.status_code == 201
    assert created.json()["next_run_at"] is not None

    monkeypatch.setattr("app.services.research.run_alert_scan", lambda db: {"checked_rules": 0, "created_events": 0, "failures": []})

    run = client.post("/api/jobs/1/run")
    assert run.status_code == 200
    assert run.json()["last_status"] == "success"

    updated = client.put(
        "/api/jobs/1",
        json={"name": "Alert scan paused", "job_type": "alert_scan", "interval_minutes": 15, "enabled": False},
    )
    assert updated.status_code == 200
    assert updated.json()["enabled"] is False
```

- [ ] **Step 6: Run failing job API test**

Run: `python -m pytest backend/tests/test_research_api.py::test_job_crud_and_manual_run -q`

Expected: FAIL with `404 Not Found` for `/api/jobs`.

- [ ] **Step 7: Implement job routes**

In `backend/app/api/research.py`, add:

- `GET /api/jobs`
- `POST /api/jobs`
- `PUT /api/jobs/{job_id}`
- `DELETE /api/jobs/{job_id}`
- `POST /api/jobs/{job_id}/run`

Create jobs with `next_run_at = utc_now() + timedelta(minutes=interval_minutes)` when enabled. Manual run must call the same job runner used by scheduler and return the updated job.

- [ ] **Step 8: Wire scheduler in FastAPI lifespan**

Modify `backend/app/main.py`:

```python
from .database import Base, SessionLocal, engine
from .services.research import run_alert_scan, run_strategy_scan_for_job
from .services.scheduler import SchedulerService

scheduler_service = SchedulerService(SessionLocal, alert_runner=run_alert_scan, strategy_runner=run_strategy_scan_for_job)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    scheduler_service.start()
    try:
        yield
    finally:
        scheduler_service.stop()
```

- [ ] **Step 9: Run scheduler and job tests**

Run: `python -m pytest backend/tests/test_scheduler_service.py backend/tests/test_research_api.py::test_job_crud_and_manual_run -q`

Expected: PASS with `3 passed`.

- [ ] **Step 10: Commit Task 7**

Run:

```powershell
git add -- backend/app/services/scheduler.py backend/app/services/research.py backend/app/main.py backend/app/api/research.py backend/app/crud.py backend/app/schemas.py backend/tests/test_scheduler_service.py backend/tests/test_research_api.py
git commit -m "feat: add research scheduler jobs"
```

Expected: commit succeeds.

## Task 8: Complete Research API Error Paths

**Files:**
- Modify: `backend/tests/test_research_api.py`
- Modify: `backend/app/api/research.py`
- Modify: `backend/app/crud.py`
- Modify: `backend/app/schemas.py`

- [ ] **Step 1: Add failing error-path tests**

Append to `backend/tests/test_research_api.py`:

```python
def test_strategy_validation_errors_are_400():
    client = make_client()

    response = client.post("/api/strategies", json={"name": "Bad", "market": "CN", "symbols": [], "conditions": []})

    assert response.status_code == 400
    assert response.json()["detail"] == "symbols_required"


def test_missing_resources_return_404():
    client = make_client()

    assert client.post("/api/strategies/999/scan").status_code == 404
    assert client.get("/api/backtests/999").status_code == 404
    assert client.put("/api/alert-events/999", json={"acknowledged": True}).status_code == 404
    assert client.post("/api/jobs/999/run").status_code == 404


def test_strategy_delete_rejects_enabled_job_reference():
    client = make_client()
    create_strategy(client)
    job = client.post(
        "/api/jobs",
        json={"name": "Strategy scan", "job_type": "strategy_scan", "strategy_id": 1, "interval_minutes": 5, "enabled": True},
    )
    assert job.status_code == 201

    response = client.delete("/api/strategies/1")

    assert response.status_code == 409
    assert response.json()["detail"] == "strategy_has_jobs"
```

- [ ] **Step 2: Run failing error-path tests**

Run: `python -m pytest backend/tests/test_research_api.py::test_strategy_validation_errors_are_400 backend/tests/test_research_api.py::test_missing_resources_return_404 backend/tests/test_research_api.py::test_strategy_delete_rejects_enabled_job_reference -q`

Expected: at least one failure because some error translations are incomplete.

- [ ] **Step 3: Implement consistent error translation**

In `backend/app/api/research.py`:

- catch `StrategyValidationError`, `AlertValidationError`, and `BacktestError` and return `400` with the exception message;
- convert missing rows to `404` with stable detail strings;
- convert enabled scheduled job references to `409 strategy_has_jobs`;
- convert legacy market-data exceptions to `502` with readable detail.

- [ ] **Step 4: Run all research API tests**

Run: `python -m pytest backend/tests/test_research_api.py -q`

Expected: PASS with all research API tests passing.

- [ ] **Step 5: Commit Task 8**

Run:

```powershell
git add -- backend/tests/test_research_api.py backend/app/api/research.py backend/app/crud.py backend/app/schemas.py
git commit -m "test: cover research api errors"
```

Expected: commit succeeds.

## Task 9: Upgrade Frontend Research Panels

**Files:**
- Modify: `frontend/index.html`
- Modify: `frontend/app.js`
- Modify: `frontend/styles.css`
- Test: `backend/test_server.py`

- [ ] **Step 1: Add failing frontend smoke assertions**

Append to `backend/test_server.py`:

```python
class FrontendResearchPanelTests(unittest.TestCase):
    def test_frontend_contains_research_api_wiring(self):
        app_js = (BACKEND_DIR.parent / "frontend" / "app.js").read_text(encoding="utf-8")
        index_html = (BACKEND_DIR.parent / "frontend" / "index.html").read_text(encoding="utf-8")

        self.assertIn("async function loadStrategies", app_js)
        self.assertIn("async function saveStrategy", app_js)
        self.assertIn("async function runBacktest", app_js)
        self.assertIn("async function saveAlertRule", app_js)
        self.assertIn("async function saveScheduledJob", app_js)
        self.assertIn("/api/strategies", app_js)
        self.assertIn("/api/backtests", app_js)
        self.assertIn("/api/alerts", app_js)
        self.assertIn("/api/jobs", app_js)
        self.assertIn('id="strategyForm"', index_html)
        self.assertIn('id="backtestForm"', index_html)
        self.assertIn('id="jobForm"', index_html)
```

- [ ] **Step 2: Run failing frontend smoke test**

Run: `python -m unittest backend.test_server.FrontendResearchPanelTests -v`

Expected: FAIL because the new form IDs and JavaScript functions are not present yet.

- [ ] **Step 3: Add HTML panels**

Modify `frontend/index.html`:

- replace the existing simple strategy panel body with a `<form id="strategyForm">` containing fields `strategyName`, `strategySymbols`, `strategyMarket`, `strategyField`, `strategyOperator`, `strategyValue`, and `strategyEnabled`;
- add buttons `saveStrategy` and `scanStrategy`;
- add containers `strategyList` and `strategyScanResults`;
- add a new `section` with `<form id="backtestForm">`, fields `backtestStrategy`, `backtestSymbol`, `backtestMarket`, `backtestCash`, `backtestFee`, button `runBacktest`, containers `backtestMetrics`, `backtestCurve`, and `backtestTrades`;
- expand the alert panel with `<form id="alertRuleForm">`, `alertRuleType`, `alertOperator`, `alertThreshold`, `alertCooldown`, `saveAlertRule`, `alertRuleList`, and `alertEventList`;
- add a `section` with `<form id="jobForm">`, `jobName`, `jobType`, `jobStrategy`, `jobInterval`, `jobEnabled`, `saveJob`, and `jobList`.

- [ ] **Step 4: Add JavaScript API client and state**

Modify `frontend/app.js` near existing state declarations:

```javascript
let savedStrategies = [];
let selectedStrategyId = null;
let backtestRuns = [];
let alertRules = [];
let alertEvents = [];
let scheduledJobs = [];

async function apiJson(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || response.statusText);
  }
  if (response.status === 204) return null;
  return response.json();
}
```

Add functions:

- `loadStrategies`
- `saveStrategy`
- `runSelectedStrategyScan`
- `loadBacktests`
- `runBacktest`
- `loadAlerts`
- `saveAlertRule`
- `runAlertScan`
- `acknowledgeAlertEvent`
- `loadJobs`
- `saveScheduledJob`
- `runScheduledJob`

Each function must update the matching state array and call render functions.

- [ ] **Step 5: Add frontend renderers**

Add render functions:

- `renderSavedStrategies`
- `renderStrategyScanResults`
- `renderBacktestPanel`
- `renderAlertRules`
- `renderAlertEvents`
- `renderJobs`
- `renderResearchPanels`

Use existing `result-row`, `metric`, and `insight-item` classes where possible. Show API errors in the relevant status span. Do not fall back to generated demo data for backtest or alert events.

- [ ] **Step 6: Wire frontend events**

At the bottom of `frontend/app.js`, add listeners:

```javascript
document.querySelector("#strategyForm").addEventListener("submit", saveStrategy);
document.querySelector("#scanStrategy").addEventListener("click", runSelectedStrategyScan);
document.querySelector("#backtestForm").addEventListener("submit", runBacktest);
document.querySelector("#alertRuleForm").addEventListener("submit", saveAlertRule);
document.querySelector("#runAlertScan").addEventListener("click", runAlertScan);
document.querySelector("#jobForm").addEventListener("submit", saveScheduledJob);
```

Update startup to call:

```javascript
renderDashboard();
loadResearchData();
loadStockDetail(currentStock());
```

where `loadResearchData` awaits strategies, backtests, alerts, and jobs with independent error handling.

- [ ] **Step 7: Add CSS styles**

Modify `frontend/styles.css` to support:

- `.research-form`
- `.research-table`
- `.compact-grid`
- `.status-pill`
- `.equity-list`
- `.job-row`

Keep the existing visual language: rounded cards, muted labels, green/red severity colors, and responsive stacking under the existing media queries.

- [ ] **Step 8: Run frontend smoke test**

Run: `python -m unittest backend.test_server.FrontendResearchPanelTests -v`

Expected: PASS with `ok`.

- [ ] **Step 9: Commit Task 9**

Run:

```powershell
git add -- frontend/index.html frontend/app.js frontend/styles.css backend/test_server.py
git commit -m "feat: add research workflow frontend"
```

Expected: commit succeeds.

## Task 10: Documentation and Full Verification

**Files:**
- Modify: `backend/README.md`
- Modify: `frontend/README.md`
- Modify: `docs/api-integration.md`

- [ ] **Step 1: Update backend API documentation**

Modify `backend/README.md` to document:

- FastAPI app entry point: `python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000`;
- strategy endpoints;
- backtest endpoints;
- alert endpoints;
- scheduler job endpoints;
- SQLite path `backend/data/stockt.db`;
- scheduler lifecycle: starts with API process and stops when process exits.

- [ ] **Step 2: Update frontend documentation**

Modify `frontend/README.md` to document:

- strategy center persistence;
- backtest workflow;
- alert event workflow;
- scheduled job controls;
- requirement that the local API must be running for persisted research workflows.

- [ ] **Step 3: Update API integration documentation**

Modify `docs/api-integration.md` to add examples for:

```text
POST /api/strategies
POST /api/strategies/{id}/scan
POST /api/backtests
POST /api/alerts
POST /api/alerts/run
POST /api/jobs
POST /api/jobs/{id}/run
```

- [ ] **Step 4: Run backend unit and API tests**

Run: `python -m pytest backend/tests -q`

Expected: PASS with all pytest tests passing.

- [ ] **Step 5: Run legacy unittest suite**

Run: `python -m unittest backend.test_server -v`

Expected: PASS with all legacy and frontend smoke tests passing.

- [ ] **Step 6: Verify FastAPI app imports**

Run: `python -c "from backend.app.main import app; print(app.title)"`

Expected output contains:

```text
StockT API
```

- [ ] **Step 7: Optional local server smoke**

Run: `python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`

Then in a second terminal request `GET http://127.0.0.1:8000/health`.

Expected response:

```json
{"status":"ok"}
```

Stop the server with `Ctrl+C` after the smoke check.

- [ ] **Step 8: Commit Task 10**

Run:

```powershell
git add -- backend/README.md frontend/README.md docs/api-integration.md
git commit -m "docs: document research workflows"
```

Expected: commit succeeds.

## Final Completion Checklist

- [ ] Persisted strategies can be created, listed, updated, deleted, and scanned.
- [ ] Strategy scans use true market-detail payloads or controlled test doubles, not frontend demo bars.
- [ ] Backtests reject insufficient history and save successful metrics, curve, and trades.
- [ ] Alert rules persist, run, respect cooldowns, and save alert events.
- [ ] Scheduled jobs persist, can be manually run, and scheduler service updates status.
- [ ] Frontend exposes strategy, backtest, alert, event, and job workflows through API-backed UI.
- [ ] `python -m pytest backend/tests -q` passes.
- [ ] `python -m unittest backend.test_server -v` passes.
- [ ] FastAPI import smoke passes.
- [ ] No implementation commits include unrelated user changes except existing files intentionally modified by each task.

## Self-Review

- Spec coverage: the plan maps persistence to Task 3, strategy scanning to Task 4, backtesting to Task 5, alerts to Task 6, scheduler jobs to Task 7, error handling to Task 8, frontend workflows to Task 9, and documentation plus verification to Task 10.
- Type consistency: public condition fields use `change_pct`, `price`, `volume_ratio`, `rsi14`, `macd_histogram`, and `ma5_above_ma20` consistently across tests, engines, APIs, and frontend.
- Scope alignment: the plan implements the approved single-user local workflow on the current FastAPI/SQLite backend, avoids free-form strategy code, avoids external notifications, and avoids multi-stock portfolio backtesting.
