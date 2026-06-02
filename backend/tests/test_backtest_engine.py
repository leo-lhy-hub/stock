from pathlib import Path
import sys


BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
for path in (PROJECT_ROOT, BACKEND_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from app.backtest.engine import BacktestEngine
from app.backtest.models import Bar
from app.backtest.strategies import MovingAverageStrategy


def make_bar(index, close, open_price=None):
    value = float(close)
    return Bar(
        date=f"2024-01-{index:02d}",
        open=float(open_price if open_price is not None else value),
        high=value + 1,
        low=max(0.01, value - 1),
        close=value,
        volume=1000,
    )


def test_moving_average_strategy_executes_signal_on_next_open():
    bars = [
        make_bar(1, 10),
        make_bar(2, 9),
        make_bar(3, 8),
        make_bar(4, 13),
        make_bar(5, 14, open_price=20),
        make_bar(6, 7),
        make_bar(7, 6, open_price=8),
    ]
    engine = BacktestEngine(
        initial_cash=1000,
        commission_rate=0,
        slippage_rate=0,
    )

    result = engine.run(
        bars=bars,
        symbol="600519",
        strategy=MovingAverageStrategy(short_window=2, long_window=3),
    )

    assert result.trades[0].direction == "BUY"
    assert result.trades[0].signal_date == "2024-01-04"
    assert result.trades[0].trade_date == "2024-01-05"
    assert result.trades[0].price == 20
    assert result.trades[0].quantity == 50

    assert result.trades[1].direction == "SELL"
    assert result.trades[1].signal_date == "2024-01-06"
    assert result.trades[1].trade_date == "2024-01-07"
    assert result.trades[1].price == 8
    assert result.trades[1].quantity == 50


def test_backtest_engine_applies_slippage_commission_and_metrics():
    bars = [
        make_bar(1, 10),
        make_bar(2, 9),
        make_bar(3, 8),
        make_bar(4, 13),
        make_bar(5, 14, open_price=10),
        make_bar(6, 7),
        make_bar(7, 6, open_price=10),
    ]
    engine = BacktestEngine(
        initial_cash=1000,
        commission_rate=0.01,
        slippage_rate=0.1,
    )

    result = engine.run(
        bars=bars,
        symbol="600519",
        strategy=MovingAverageStrategy(short_window=2, long_window=3),
    )

    buy = result.trades[0]
    sell = result.trades[1]
    assert buy.price == 11
    assert buy.quantity == 90
    assert buy.commission == 9.9
    assert buy.cash == 0.1

    assert sell.price == 9
    assert sell.commission == 8.1
    assert sell.cash == 802.0
    assert result.summary.final_asset == 802.0
    assert result.summary.total_return == -0.198
    assert result.summary.total_trades == 2
    assert result.summary.profitable_trades == 0
    assert result.summary.losing_trades == 1
    assert result.summary.win_rate == 0
    assert result.summary.max_drawdown < 0
    assert result.daily_returns[0].daily_return == 0
    assert len(result.daily_returns) == len(bars)
