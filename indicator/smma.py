from typing import Optional

import pandas as pd

from common.chart import Chart
from indicator.ma import MovingAverage
from common.enumerations import BarPriceType
from common.logger_factory import LoggerFactory
from custommath.ma import compute_smma

logger = LoggerFactory.get_logger('SMMA')


class SMMA(MovingAverage):

    def __init__(self, chart: Chart, period: int, price_type: BarPriceType = BarPriceType.CLOSE):
        if chart.extension_size < period:
            raise ValueError('Computing SMMA requires a chart with an extension_size greater or equal than its period')
        super().__init__(chart, period, price_type)

    @property
    def values(self) -> Optional[pd.Series]:
        if not self._chart_has_changed():
            return self._data
        num_bars_required = self._chart.num_bars + self._period
        X = self._chart.extended_data[self._price_type.value][-num_bars_required:]
        self._data = compute_smma(X, period=self._period)
        return self._data

    @property
    def price_type(self):
        return self._price_type
