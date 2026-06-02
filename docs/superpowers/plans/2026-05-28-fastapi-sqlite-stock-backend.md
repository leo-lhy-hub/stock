# FastAPI SQLite Stock Backend Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first FastAPI + SQLAlchemy + SQLite backend foundation for Stock reference data.

**Architecture:** Add a new `backend/app/` package with isolated database, model, schema, CRUD, and route modules. Keep the existing `backend/server.py` market-data prototype untouched so this phase stays focused on persistence and CRUD.

**Tech Stack:** Python, FastAPI, SQLAlchemy, SQLite, Pydantic, pytest.

---

## File Structure

- Create `backend/app/__init__.py`: package marker.
- Create `backend/app/database.py`: SQLAlchemy engine, session factory, declarative base, and dependency.
- Create `backend/app/models.py`: `Stock` ORM model.
- Create `backend/app/schemas.py`: Pydantic request/response schemas.
- Create `backend/app/crud.py`: database operations and duplicate-symbol handling helpers.
- Create `backend/app/api/__init__.py`: API package marker.
- Create `backend/app/api/stocks.py`: stock CRUD routes.
- Create `backend/app/main.py`: FastAPI app, router registration, startup table creation, health endpoint.
- Create `backend/tests/test_stock_api.py`: FastAPI API tests using temporary SQLite.
- Create `backend/requirements.txt`: runtime and test dependencies.
- Modify `backend/README.md`: document the new FastAPI entry point and SQLite location.
- Modify `start_api.ps1`: prefer `uvicorn backend.app.main:app`.

### Task 1: Write Failing API Tests

**Files:**
- Create: `backend/tests/test_stock_api.py`

- [ ] **Step 1: Write tests for health, create/list/read, duplicates, update, and delete**

```python
from pathlib import Path
import sys

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.database import Base, get_db
from app.main import app


def make_client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    return client


def test_health_check():
    client = make_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_list_and_read_stock_from_database():
    client = make_client()
    payload = {
        "symbol": "aapl",
        "name": "Apple Inc.",
        "market": "US",
        "exchange": "NASDAQ",
        "currency": "USD",
    }

    created = client.post("/api/stocks", json=payload)
    assert created.status_code == 201
    stock = created.json()
    assert stock["id"] == 1
    assert stock["symbol"] == "AAPL"
    assert stock["name"] == "Apple Inc."

    listed = client.get("/api/stocks")
    assert listed.status_code == 200
    assert listed.json()[0]["symbol"] == "AAPL"

    fetched = client.get("/api/stocks/1")
    assert fetched.status_code == 200
    assert fetched.json()["currency"] == "USD"


def test_duplicate_symbol_returns_conflict():
    client = make_client()
    payload = {"symbol": "AAPL", "name": "Apple Inc.", "market": "US"}

    assert client.post("/api/stocks", json=payload).status_code == 201
    duplicate = client.post("/api/stocks", json=payload)

    assert duplicate.status_code == 409
    assert duplicate.json()["detail"] == "stock_symbol_exists"


def test_update_and_delete_stock():
    client = make_client()
    created = client.post(
        "/api/stocks",
        json={"symbol": "600519", "name": "Kweichow Moutai", "market": "CN"},
    )
    stock_id = created.json()["id"]

    updated = client.put(
        f"/api/stocks/{stock_id}",
        json={
            "symbol": "600519",
            "name": "Kweichow Moutai Co.",
            "market": "CN",
            "exchange": "SSE",
            "currency": "CNY",
        },
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Kweichow Moutai Co."
    assert updated.json()["exchange"] == "SSE"

    deleted = client.delete(f"/api/stocks/{stock_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/stocks/{stock_id}").status_code == 404
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest backend/tests/test_stock_api.py -q`

Expected: FAIL because `app.database` and `app.main` do not exist yet.

### Task 2: Implement Database, Model, Schemas, CRUD, and Routes

**Files:**
- Create: `backend/app/__init__.py`
- Create: `backend/app/database.py`
- Create: `backend/app/models.py`
- Create: `backend/app/schemas.py`
- Create: `backend/app/crud.py`
- Create: `backend/app/api/__init__.py`
- Create: `backend/app/api/stocks.py`
- Create: `backend/app/main.py`

- [ ] **Step 1: Add SQLAlchemy database setup**

```python
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DATABASE_URL = f"sqlite:///{DATA_DIR / 'stockt.db'}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

- [ ] **Step 2: Add the `Stock` ORM model**

```python
from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from .database import Base


class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(32), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    market = Column(String(16), nullable=False, index=True)
    exchange = Column(String(64), nullable=True)
    currency = Column(String(16), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
```

- [ ] **Step 3: Add Pydantic schemas**

```python
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StockBase(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=32)
    name: str = Field(..., min_length=1, max_length=255)
    market: str = Field(..., min_length=1, max_length=16)
    exchange: str | None = Field(default=None, max_length=64)
    currency: str | None = Field(default=None, max_length=16)

    @field_validator("symbol", "market")
    @classmethod
    def uppercase_code(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("name", "exchange", "currency")
    @classmethod
    def strip_text(cls, value: str | None) -> str | None:
        return value.strip() if isinstance(value, str) else value


class StockCreate(StockBase):
    pass


class StockUpdate(StockBase):
    pass


class StockRead(StockBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
```

- [ ] **Step 4: Add CRUD helpers and routes**

Implement `create_stock`, `list_stocks`, `get_stock`, `update_stock`, `delete_stock`, then wire HTTP endpoints in `api/stocks.py`.

- [ ] **Step 5: Add app factory and health endpoint**

Register the stock router under `/api/stocks` and call `Base.metadata.create_all(bind=engine)` on startup.

### Task 3: Verify and Document

**Files:**
- Create: `backend/requirements.txt`
- Modify: `backend/README.md`
- Modify: `start_api.ps1`

- [ ] **Step 1: Add dependencies**

```text
fastapi>=0.115,<1
uvicorn[standard]>=0.30,<1
SQLAlchemy>=2.0,<3
pytest>=8,<9
httpx>=0.27,<1
```

- [ ] **Step 2: Run verification**

Run: `python -m pytest backend/tests/test_stock_api.py -q`

Expected: PASS with all Stock API tests passing.

- [ ] **Step 3: Confirm the app imports**

Run: `python -c "from backend.app.main import app; print(app.title)"`

Expected: `StockT API`

