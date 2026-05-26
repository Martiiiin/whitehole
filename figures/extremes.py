import numpy as np
import pandas as pd
from common.enumerations import BarPriceType
from indicator.ma import MovingAverage


class ExtremeLevelsDetector:
    def __init__(self, ma: MovingAverage, tolerance=0.05, K=2):
        self._ma = ma
        self._chart = ma.chart
        self._tolerance = tolerance
        self._K = K
        self._std = None
        self._min_ilocs = None
        self._max_ilocs = None
        self._chart_last_bar: pd.Series = self._chart.last_bar

    @property
    def min_ilocs(self):
        self._update_extremes()
        return self._min_ilocs

    @property
    def max_ilocs(self):
        self._update_extremes()
        return self._max_ilocs

    def _update_extremes(self):
        if not self._chart_has_changed():
            return
        x = self._chart.get_prices(BarPriceType.CLOSE)
        self._std = np.sqrt(np.mean((x - self._ma.values) ** 2))
        dxb = np.where(np.diff(x) > 0, 1, -1)
        dxbs = np.roll(dxb, -1)
        extremes_as_zeroes = dxb + dxbs
        self._min_ilocs = np.where(np.logical_and(dxb == -1, extremes_as_zeroes == 0) == 1)[0] + 1
        self._max_ilocs = np.where(np.logical_and(dxb == 1, extremes_as_zeroes == 0) == 1)[0] + 1

    def is_price_at_support(self, price: float) -> bool:
        """
        We consider that a price is at support when we can find at least K values in min_ilocs such that
        the minimum price at those locations is between [price - tolerance*std, price + tolerance*std]
        """
        self._update_extremes()
        extreme_prices = self._chart.get_prices(BarPriceType.LOW).iloc[self._min_ilocs]
        matches = np.logical_and(extreme_prices > price - self._std * self._tolerance,
                                 extreme_prices < price + self._std * self._tolerance)
        return self._K <= np.sum(matches == 1)

    def is_price_at_resistance(self, price: float) -> bool:
        """
        We consider that a price is at support when we can find at least K values in max_ilocs such that
        the maximum price at those locations is between [price - tolerance*std, price + tolerance*std]
        """
        self._update_extremes()
        extreme_prices = self._chart.get_prices(BarPriceType.HIGH).iloc[self._max_ilocs]
        matches = np.logical_and(extreme_prices > price - self._std * self._tolerance,
                                 extreme_prices < price + self._std * self._tolerance)
        return self._K <= np.sum(matches == 1)

    def _chart_has_changed(self) -> bool:
        if self._min_ilocs is None:
            return True
        last_remembered_price = self._chart_last_bar.loc[BarPriceType.CLOSE.value]
        last_remembered_timestamp = self._chart_last_bar.name
        last_price = self._chart.get_last_bar_price(BarPriceType.CLOSE)
        last_timestamp = self._chart.last_bar_timestamp

        if last_remembered_timestamp == last_timestamp and last_remembered_price == last_price:
            return False
        self._chart_last_bar = self._chart.last_bar
        return True
