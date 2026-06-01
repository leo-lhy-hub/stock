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


def test_create_rejects_blank_string_fields_after_trimming():
    client = make_client()

    response = client.post(
        "/api/stocks",
        json={"symbol": "   ", "name": "   ", "market": "   "},
    )

    assert response.status_code == 422


def test_update_rejects_duplicate_symbol():
    client = make_client()
    first = client.post("/api/stocks", json={"symbol": "AAPL", "name": "Apple Inc.", "market": "US"})
    second = client.post("/api/stocks", json={"symbol": "MSFT", "name": "Microsoft", "market": "US"})

    duplicate = client.put(
        f"/api/stocks/{second.json()['id']}",
        json={"symbol": first.json()["symbol"], "name": "Microsoft", "market": "US"},
    )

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
