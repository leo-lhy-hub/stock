from collections import defaultdict

from .metrics import (
    annual_return,
    daily_return_curve,
    drawdown_curve,
    pct,
    round_money,
    sharpe_ratio,
    trade_win_stats,
)
from .models import BacktestResult, BacktestSummary, Bar, EquityPoint, PositionRecord, TradeRecord
from .strategies import MovingAverageStrategy, Signal


class BacktestEngine:
    def __init__(self, initial_cash: float, commission_rate: float = 0.0003, slippage_rate: float = 0.001):
        self.initial_cash = float(initial_cash)
        self.commission_rate = float(commission_rate)
        self.slippage_rate = float(slippage_rate)

    def run(
        self,
        bars: list[Bar],
        symbol: str,
        strategy: MovingAverageStrategy,
        benchmark_bars: list[Bar] | None = None,
    ) -> BacktestResult:
        if len(bars) < strategy.long_window + 1:
            raise ValueError("history_data_too_short")

        signals_by_execution_day: dict[int, list[Signal]] = defaultdict(list)
        for signal in strategy.signals(bars):
            signals_by_execution_day[signal.execute_index].append(signal)

        cash = self.initial_cash
        position = 0
        trades: list[TradeRecord] = []
        positions: list[PositionRecord] = []

        for index, bar in enumerate(bars):
            for signal in signals_by_execution_day.get(index, []):
                if signal.direction == "BUY" and position == 0:
                    execution_price = bar.open * (1 + self.slippage_rate)
                    affordable = int(cash // (execution_price * (1 + self.commission_rate)))
                    if affordable <= 0:
                        continue
                    amount = execution_price * affordable
                    commission = amount * self.commission_rate
                    cash -= amount + commission
                    position += affordable
                    trades.append(
                        self._trade(
                            bar=bar,
                            signal=signal,
                            symbol=symbol,
                            direction="BUY",
                            price=execution_price,
                            quantity=affordable,
                            commission=commission,
                            amount=amount,
                            cash=cash,
                            position=position,
                        )
                    )
                elif signal.direction == "SELL" and position > 0:
                    execution_price = bar.open * (1 - self.slippage_rate)
                    quantity = position
                    amount = execution_price * quantity
                    commission = amount * self.commission_rate
                    cash += amount - commission
                    position = 0
                    trades.append(
                        self._trade(
                            bar=bar,
                            signal=signal,
                            symbol=symbol,
                            direction="SELL",
                            price=execution_price,
                            quantity=quantity,
                            commission=commission,
                            amount=amount,
                            cash=cash,
                            position=position,
                        )
                    )

            market_value = position * bar.close
            positions.append(
                PositionRecord(
                    date=bar.date,
                    cash=round_money(cash),
                    position=position,
                    close=round_money(bar.close),
                    market_value=round_money(market_value),
                    total_asset=round_money(cash + market_value),
                )
            )

        equity = self._equity_curve(positions, benchmark_bars)
        drawdowns = drawdown_curve(positions)
        daily_returns = daily_return_curve(positions)
        values = [point.total_asset for point in positions]
        profitable, closed, win_rate = trade_win_stats(trades)
        benchmark_values = [point.benchmark_asset for point in equity if point.benchmark_asset is not None]
        benchmark_return = (
            pct(benchmark_values[-1] / benchmark_values[0] - 1)
            if len(benchmark_values) >= 2 and benchmark_values[0] != 0
            else None
        )
        summary = BacktestSummary(
            initial_cash=round_money(self.initial_cash),
            final_asset=round_money(values[-1]),
            total_return=pct(values[-1] / self.initial_cash - 1),
            annual_return=annual_return(self.initial_cash, values[-1], len(values)),
            max_drawdown=min((point.drawdown for point in drawdowns), default=0),
            sharpe=sharpe_ratio(values),
            win_rate=win_rate,
            total_trades=len(trades),
            profitable_trades=profitable,
            losing_trades=max(0, closed - profitable),
            benchmark_return=benchmark_return,
        )
        return BacktestResult(
            summary=summary,
            equity_curve=equity,
            drawdown_curve=drawdowns,
            daily_returns=daily_returns,
            trades=trades,
            positions=positions,
        )

    def _trade(
        self,
        bar: Bar,
        signal: Signal,
        symbol: str,
        direction: str,
        price: float,
        quantity: int,
        commission: float,
        amount: float,
        cash: float,
        position: int,
    ) -> TradeRecord:
        return TradeRecord(
            trade_date=bar.date,
            signal_date=signal.date,
            symbol=symbol,
            direction=direction,
            price=round_money(price),
            quantity=quantity,
            commission=round_money(commission),
            amount=round_money(amount),
            cash=round_money(cash),
            position=position,
            total_asset=round_money(cash + position * bar.close),
        )

    def _equity_curve(self, positions: list[PositionRecord], benchmark_bars: list[Bar] | None) -> list[EquityPoint]:
        benchmark_by_date = {bar.date: bar.close for bar in benchmark_bars or []}
        first_benchmark = next((benchmark_by_date.get(position.date) for position in positions if benchmark_by_date.get(position.date)), None)
        result = []
        for position in positions:
            benchmark_close = benchmark_by_date.get(position.date)
            benchmark_asset = None
            if first_benchmark and benchmark_close:
                benchmark_asset = round_money(self.initial_cash * (benchmark_close / first_benchmark))
            result.append(
                EquityPoint(
                    date=position.date,
                    total_asset=position.total_asset,
                    benchmark_asset=benchmark_asset,
                )
            )
        return result
