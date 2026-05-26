from typing import Optional
import pandas as pd

from common.chart import Chart
from common.enumerations import BarPriceType
from indicator.indicator import Indicator


class MovingAverage(Indicator):
    def __init__(self, chart: Chart, period: int, price_type: BarPriceType):
        super().__init__(chart)
        self._period = period
        self._price_type = price_type

    @property
    def values(self) -> Optional[pd.Series]:
        return None

    @property
    def period(self) -> int:
        return self._period
