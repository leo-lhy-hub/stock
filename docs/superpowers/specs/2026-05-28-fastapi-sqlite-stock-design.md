# FastAPI SQLite Stock Backend Design

## Goal

Build the first formal StockT backend foundation with Python, FastAPI, SQLite, and SQLAlchemy. This phase stores stock reference data only and leaves the existing standard-library market-data prototype in place for later migration.

## Scope

This phase includes:

- A FastAPI application entry point.
- A SQLite database connection managed through SQLAlchemy.
- A `stocks` table for stock reference data.
- REST endpoints to create, list, read, update, and delete stocks.
- Automated tests for health, database-backed CRUD behavior, duplicate symbols, and missing records.
- Basic backend dependency and run documentation.

This phase does not include:

- Persisting quote snapshots.
- Persisting daily bars.
- Migrating the existing `backend/server.py` market-data proxy.
- Adding Alembic migrations.

## Architecture

The new backend lives under `backend/app/` as a small FastAPI package. `main.py` owns application creation and startup table creation, `database.py` owns SQLAlchemy engine/session setup, `models.py` owns ORM models, `schemas.py` owns request and response contracts, `crud.py` owns database operations, and `api/stocks.py` owns HTTP routing.

SQLite stores data in `backend/data/stockt.db` by default. Tests override the database dependency with a temporary SQLite database so test data does not touch the local development database.

## Data Model

`stocks` fields:

- `id`: integer primary key.
- `symbol`: required string, unique and indexed.
- `name`: required string.
- `market`: required string, such as `CN`, `HK`, or `US`.
- `exchange`: optional string.
- `currency`: optional string.
- `created_at`: UTC timestamp.
- `updated_at`: UTC timestamp.

`symbol` is normalized to uppercase before storage so `aapl` and `AAPL` conflict consistently.

## API Contract

- `GET /health` returns `{"status": "ok"}`.
- `POST /api/stocks` creates a stock and returns `201`.
- `GET /api/stocks` lists stocks ordered by `id`.
- `GET /api/stocks/{stock_id}` returns one stock or `404`.
- `PUT /api/stocks/{stock_id}` updates one stock or returns `404`; duplicate symbol returns `409`.
- `DELETE /api/stocks/{stock_id}` deletes one stock and returns `204`; missing stock returns `404`.

Duplicate `symbol` on create or update returns `409` with a stable `detail` message.

## Error Handling

Route handlers translate database-level uniqueness conflicts into HTTP `409`. Missing rows become HTTP `404`. Validation errors are left to FastAPI/Pydantic.

## Testing

Tests use FastAPI's `TestClient` and a temporary SQLite file. The test suite verifies that:

- `/health` responds successfully.
- Creating a stock persists it to the database.
- Listing and reading stocks returns database-backed data.
- Duplicate symbols are rejected.
- Updating a stock changes persisted fields.
- Deleting a stock removes it from later reads.

