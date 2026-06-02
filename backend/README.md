# Backend

StockT now has a FastAPI + SQLAlchemy + SQLite backend foundation for stock reference data.

## FastAPI App

Install dependencies in the local backend virtual environment:

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

Run the API:

```powershell
.\start_api.ps1
```

Or run it directly:

```powershell
backend\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

SQLite data is stored at:

```text
backend/data/stockt.db
```

Core endpoints:

```text
GET    /health
POST   /api/stocks
GET    /api/stocks
GET    /api/stocks/{stock_id}
PUT    /api/stocks/{stock_id}
DELETE /api/stocks/{stock_id}
```

Frontend compatibility endpoints:

```text
GET /api/stocks/search?q=AAPL&market=all
GET /api/stocks/detail?symbol=AAPL&market=US&secid=105.AAPL
```

These compatibility endpoints reuse the legacy market-data functions in `backend/server.py` so the current static frontend can keep loading search results and stock detail data while the new FastAPI backend grows.

`POST /api/stocks` example:

```json
{
  "symbol": "AAPL",
  "name": "Apple Inc.",
  "market": "US",
  "exchange": "NASDAQ",
  "currency": "USD"
}
```

Duplicate symbols return `409` with `stock_symbol_exists`.

Run tests:

```powershell
backend\.venv\Scripts\python.exe -m pytest backend\tests\test_stock_api.py -q
```

## Legacy Market-Data Prototype

The old standard-library market-data prototype remains in `backend/server.py` for reference and later migration. It is not part of the new FastAPI/SQLite foundation yet.
