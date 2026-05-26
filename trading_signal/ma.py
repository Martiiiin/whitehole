import numpy as np

from common.enumerations import BarPriceType, Signal
from indicator.ma import MovingAverage
from trading_signal.detector import OpenSignalDetector


class MovingAverageDetector(OpenSignalDetector):
    def __init__(self, ma: MovingAverage):
        super().__init__()
        self._chart = ma.chart
        self._ma = ma

    def scan(self) -> Signal:
        deltama = np.diff(self._ma.values)

        if deltama[-1] < 0:
            selector = deltama < 0
            max_prices = self._chart.get_prices(BarPriceType.HIGH).to_numpy()[1:][selector]
            ma_at_max_prices = self._ma.values.to_numpy()[1:][selector]
            X = max_prices - ma_at_max_prices
            X = X[X > 0]
            if len(X) > 0:
                mu = np.mean(X)
                std = np.std(X)
                max_allowed = mu + 2 * std
                x_test = self._chart.get_prices(BarPriceType.CLOSE).iloc[-1] - self._ma.values.iloc[-1]
                return Signal.SELL if x_test < max_allowed else Signal.NONE
            else:
                return Signal.NONE

        if deltama[-1] > 0:
            selector = deltama > 0
            min_prices = self._chart.get_prices(BarPriceType.LOW).to_numpy()[1:][selector]
            ma_at_min_prices = self._ma.values.to_numpy()[1:][selector]
            X = ma_at_min_prices - min_prices
            X = X[X > 0]
            if len(X) > 0:
                mu = np.mean(X)
                std = np.std(X)
                max_allowed = mu + 2 * std
                x_test = self._ma.values.iloc[-1] - self._chart.get_prices(BarPriceType.CLOSE).iloc[-1]
                return Signal.BUY if x_test < max_allowed else Signal.NONE
            else:
                return Signal.NONE

        return Signal.NONE
