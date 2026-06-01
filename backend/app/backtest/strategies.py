from dataclasses import dataclass

from .models import Bar


@dataclass(frozen=True)
class Signal:
    date: str
    direction: str
    execute_index: int


def simple_moving_average(values: list[float], window: int) -> list[float | None]:
    series: list[float | None] = []
    for index, _ in enumerate(values):
        if index < window - 1:
            series.append(None)
            continue
        subset = values[index - window + 1 : index + 1]
        series.append(sum(subset) / window)
    return series


@dataclass(frozen=True)
class MovingAverageStrategy:
    short_window: int
    long_window: int

    def __post_init__(self):
        if self.short_window <= 0 or self.long_window <= 0:
            raise ValueError("window_must_be_positive")
        if self.short_window >= self.long_window:
            raise ValueError("short_window_must_be_less_than_long_window")

    def signals(self, bars: list[Bar]) -> list[Signal]:
        closes = [bar.close for bar in bars]
        short_ma = simple_moving_average(closes, self.short_window)
        long_ma = simple_moving_average(closes, self.long_window)
        result: list[Signal] = []

        for index in range(1, len(bars) - 1):
            previous_short = short_ma[index - 1]
            previous_long = long_ma[index - 1]
            current_short = short_ma[index]
            current_long = long_ma[index]
            if None in (previous_short, previous_long, current_short, current_long):
                continue
            if previous_short <= previous_long and current_short > current_long:
                result.append(Signal(date=bars[index].date, direction="BUY", execute_index=index + 1))
            elif previous_short >= previous_long and current_short < current_long:
                result.append(Signal(date=bars[index].date, direction="SELL", execute_index=index + 1))
        return result
