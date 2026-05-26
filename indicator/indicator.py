from abc import ABC, abstractmethod
from typing import Optional

import pandas as pd

# AlgoTrading
from common.chart import Chart
from common.enumerations import BarPriceType


class Indicator(ABC):
    def __init__(self, chart: Chart):
        self._chart = chart
        self._chart_last_bar: pd.Series = self._chart.last_bar
        self._data = None

    @abstractmethod
    def values(self) -> Optional[pd.Series]:
        pass

    @property
    def chart(self):
        return self._chart

    def _chart_has_changed(self) -> bool:
        if self._data is None:
            return True
        last_remembered_price = self._chart_last_bar.loc[BarPriceType.CLOSE.value]
        last_remembered_timestamp = self._chart_last_bar.name
        last_price = self._chart.get_last_bar_price(BarPriceType.CLOSE)
        last_timestamp = self._chart.last_bar_timestamp

        if last_remembered_timestamp == last_timestamp and last_remembered_price == last_price:
            return False
        self._chart_last_bar = self._chart.last_bar
        return True
