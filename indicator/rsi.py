from typing import Optional
import pandas as pd

from common.chart import Chart
from common.enumerations import BarPriceType
from indicator.indicator import Indicator
from custommath.ma import compute_smma


class RSI(Indicator):
    def __init__(self, chart: Chart, period: int):
        super().__init__(chart)
        self._period = period

    @property
    def values(self) -> Optional[pd.Series]:
        if not self._chart_has_changed():
            return self._data
        closing_prices = self._chart.get_prices_with_extension(BarPriceType.CLOSE, self._period + 1)
        prev_closing_prices = closing_prices.shift(periods=1)
        d = (closing_prices - prev_closing_prices)[1:]
        up_changes = d.copy()
        up_changes[up_changes < 0] = 0
        down_changes = d.copy()
        down_changes[down_changes > 0] = 0
        down_changes = down_changes.abs()

        up_changes_smma = compute_smma(up_changes, period=self._period)
        down_changes_smma = compute_smma(down_changes, period=self._period)
        rs = up_changes_smma / down_changes_smma
        self._data = 100 - 100 / (1 + rs)
        return self._data
