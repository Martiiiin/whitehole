from typing import Optional

import pandas as pd
from common.chart import Chart
from indicator.indicator import Indicator
from common.enumerations import BarPriceType
from common.logger_factory import LoggerFactory

logger = LoggerFactory.get_logger('Std')


class StdBands(Indicator):
    
    def __init__(self, chart: Chart, price_type: BarPriceType, period=13):
        super().__init__(chart)
        self._period = period
        self._price_type = price_type

    @property
    def values(self) -> Optional[pd.Series]:
        if not self._chart_has_changed():
            return self._data
        if self._chart.extension_size < self._period - 1:
            logger.error('Computing StdBands requires a chart with an extension_size greater or equal to its period - 1')
            return None
        self._data = self._chart.get_prices_with_extension(self._price_type, self._period - 1).rolling(self._period).std()
        self._data = self._data[self._period - 1:]
        return self._data
