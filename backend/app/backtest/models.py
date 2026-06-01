from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field, field_validator


@dataclass(frozen=True)
class Bar:
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass(frozen=True)
class TradeRecord:
    trade_date: str
    signal_date: str
    symbol: str
    direction: Literal["BUY", "SELL"]
    price: float
    quantity: int
    commission: float
    amount: float
    cash: float
    position: int
    total_asset: float

    def to_api(self):
        return {
            "tradeDate": self.trade_date,
            "signalDate": self.signal_date,
            "symbol": self.symbol,
            "direction": self.direction,
            "price": self.price,
            "quantity": self.quantity,
            "commission": self.commission,
            "amount": self.amount,
            "cash": self.cash,
            "position": self.position,
            "totalAsset": self.total_asset,
        }


@dataclass(frozen=True)
class PositionRecord:
    date: str
    cash: float
    position: int
    close: float
    market_value: float
    total_asset: float

    def to_api(self):
        return {
            "date": self.date,
            "cash": self.cash,
            "position": self.position,
            "close": self.close,
            "marketValue": self.market_value,
            "totalAsset": self.total_asset,
        }


@dataclass(frozen=True)
class EquityPoint:
    date: str
    total_asset: float
    benchmark_asset: float | None = None

    def to_api(self):
        return {
            "date": self.date,
            "totalAsset": self.total_asset,
            "benchmarkAsset": self.benchmark_asset,
        }


@dataclass(frozen=True)
class DrawdownPoint:
    date: str
    drawdown: float

    def to_api(self):
        return {"date": self.date, "drawdown": self.drawdown}


@dataclass(frozen=True)
class DailyReturnPoint:
    date: str
    daily_return: float

    def to_api(self):
        return {"date": self.date, "dailyReturn": self.daily_return}


@dataclass(frozen=True)
class BacktestSummary:
    initial_cash: float
    final_asset: float
    total_return: float
    annual_return: float
    max_drawdown: float
    sharpe: float
    win_rate: float
    total_trades: int
    profitable_trades: int
    losing_trades: int
    benchmark_return: float | None

    def to_api(self):
        return {
            "initialCash": self.initial_cash,
            "finalAsset": self.final_asset,
            "totalReturn": self.total_return,
            "annualReturn": self.annual_return,
            "maxDrawdown": self.max_drawdown,
            "sharpe": self.sharpe,
            "sharpeRatio": self.sharpe,
            "winRate": self.win_rate,
            "totalTrades": self.total_trades,
            "profitableTrades": self.profitable_trades,
            "losingTrades": self.losing_trades,
            "benchmarkReturn": self.benchmark_return,
        }


@dataclass(frozen=True)
class BacktestResult:
    summary: BacktestSummary
    equity_curve: list[EquityPoint]
    drawdown_curve: list[DrawdownPoint]
    daily_returns: list[DailyReturnPoint]
    trades: list[TradeRecord]
    positions: list[PositionRecord]


class BacktestRequest(BaseModel):
    symbol: str
    market: str = "CN"
    start_date: str = Field(alias="startDate")
    end_date: str = Field(alias="endDate")
    strategy_type: str = Field(default="moving_average", alias="strategyType")
    initial_cash: float = Field(default=100000, alias="initialCash", gt=0)
    short_window: int = Field(default=20, alias="shortWindow", ge=1)
    long_window: int = Field(default=60, alias="longWindow", ge=2)
    commission_rate: float = Field(default=0.0003, alias="commissionRate", ge=0, le=0.1)
    slippage_rate: float = Field(default=0.001, alias="slippageRate", ge=0, le=0.1)
    benchmark_symbol: str | None = Field(default="000300", alias="benchmarkSymbol")

    @field_validator("symbol", "market", "start_date", "end_date")
    @classmethod
    def strip_required_text(cls, value):
        text = str(value).strip()
        if not text:
            raise ValueError("blank_value")
        return text

    @field_validator("benchmark_symbol")
    @classmethod
    def strip_optional_text(cls, value):
        if value is None:
            return None
        text = str(value).strip()
        return text or None
