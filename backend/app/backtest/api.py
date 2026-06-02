from fastapi import APIRouter, HTTPException, status

from .data_loader import DATA_SOURCE_ERRORS, get_stock_name, load_benchmark_history, load_history
from .engine import BacktestEngine
from .models import BacktestRequest
from .strategies import MovingAverageStrategy


router = APIRouter(prefix="/api/backtest", tags=["backtest"])


@router.post("/run")
def run_backtest(request: BacktestRequest):
    if request.strategy_type != "moving_average":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="strategy_not_supported")

    try:
        strategy = MovingAverageStrategy(
            short_window=request.short_window,
            long_window=request.long_window,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    try:
        bars = load_history(request.symbol, request.market, request.start_date, request.end_date)
        if not bars:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="history_data_empty")
        benchmark_bars = load_benchmark_history(request.benchmark_symbol, request.start_date, request.end_date)
        name = get_stock_name(request.symbol, request.market)
        result = BacktestEngine(
            initial_cash=request.initial_cash,
            commission_rate=request.commission_rate,
            slippage_rate=request.slippage_rate,
        ).run(
            bars=bars,
            symbol=request.symbol,
            strategy=strategy,
            benchmark_bars=benchmark_bars,
        )
    except HTTPException:
        raise
    except DATA_SOURCE_ERRORS as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{type(exc).__name__}: {exc}",
        ) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return {
        "source": "tencent",
        "symbol": request.symbol,
        "name": name,
        "market": request.market,
        "strategy": {
            "type": request.strategy_type,
            "shortWindow": request.short_window,
            "longWindow": request.long_window,
        },
        "summary": result.summary.to_api(),
        "equityCurve": [point.to_api() for point in result.equity_curve],
        "drawdownCurve": [point.to_api() for point in result.drawdown_curve],
        "dailyReturns": [point.to_api() for point in result.daily_returns],
        "trades": [trade.to_api() for trade in result.trades],
        "positions": [position.to_api() for position in result.positions],
    }
