from statistics import mean, pstdev

from .models import DailyReturnPoint, DrawdownPoint, PositionRecord, TradeRecord


def round_money(value: float) -> float:
    return round(value + 0, 4)


def pct(value: float) -> float:
    return round(value + 0, 6)


def daily_returns(values: list[float]) -> list[float]:
    returns = []
    for index in range(1, len(values)):
        previous = values[index - 1]
        returns.append(0 if previous == 0 else values[index] / previous - 1)
    return returns


def daily_return_curve(positions: list[PositionRecord]) -> list[DailyReturnPoint]:
    if not positions:
        return []
    values = [position.total_asset for position in positions]
    returns = [0, *daily_returns(values)]
    return [
        DailyReturnPoint(date=position.date, daily_return=pct(returns[index]))
        for index, position in enumerate(positions)
    ]


def drawdown_curve(positions: list[PositionRecord]) -> list[DrawdownPoint]:
    high_water = 0.0
    result = []
    for position in positions:
        high_water = max(high_water, position.total_asset)
        drawdown = 0 if high_water == 0 else position.total_asset / high_water - 1
        result.append(DrawdownPoint(date=position.date, drawdown=pct(drawdown)))
    return result


def annual_return(initial_cash: float, final_asset: float, periods: int) -> float:
    if initial_cash <= 0 or periods <= 1:
        return 0
    return pct((final_asset / initial_cash) ** (252 / periods) - 1)


def sharpe_ratio(values: list[float]) -> float:
    returns = daily_returns(values)
    if len(returns) < 2:
        return 0
    volatility = pstdev(returns)
    if volatility == 0:
        return 0
    return round((mean(returns) / volatility) * (252**0.5), 6)


def trade_win_stats(trades: list[TradeRecord]) -> tuple[int, int, float]:
    profitable = 0
    closed = 0
    entry_cost = None
    for trade in trades:
        if trade.direction == "BUY":
            entry_cost = trade.amount + trade.commission
        elif trade.direction == "SELL" and entry_cost is not None:
            closed += 1
            if trade.amount - trade.commission > entry_cost:
                profitable += 1
            entry_cost = None
    return profitable, closed, pct(profitable / closed) if closed else 0
