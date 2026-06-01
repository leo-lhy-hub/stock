from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models
from .backtest.api import router as backtest_router
from .api.data_sources import router as data_sources_router
from .api.market_data import router as market_data_router
from .api.stocks import router as stocks_router
from .database import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="StockT API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(data_sources_router)
app.include_router(backtest_router)
app.include_router(market_data_router)
app.include_router(stocks_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
