from enum import Enum
from typing import Optional

import pandas as pd
import numpy as np

from common.chart import Chart
from indicator.ma import MovingAverage
from common.enumerations import BarPriceType
from custommath.ema_operation import compute_ema

# Utils
from common.logger_factory import LoggerFactory


logger = LoggerFactory.get_logger('EMA')


class EMA(MovingAverage):

    def __init__(self, chart: Chart, price_type: BarPriceType, period: int):
        super().__init__(chart, period, price_type)
        self._period = period
        self._price_type = price_type
        self._data = None

    @property
    def values(self) -> Optional[pd.Series]:
        if not self._chart_has_changed():
            return self._data
        if self._chart.extension_size < self._period:
            logger.error('Computing an EMA requires a chart with an extension_size greater or equal to its period')
            return None
        num_bars_required = self._chart.num_bars + self._period
        X = self._chart.extended_data[self._price_type.value][-num_bars_required:]
        self._data = compute_ema(X, period=self._period)
        return self._data

    @property
    def price_type(self):
        return self._price_type

    def get_weighted_ongoing(self):
        """
        This is used only when the chart's attribute _with_ongoing_bar is set to True
        returns the last sample being generated as the aggregation of
        the ongoing sample and the last consolidated sample.
        """
        a = (self._chart.next_bar_timestamp - self._chart.last_polled_timestamp) / self._chart._time_frame.duration_as_seconds_timestamp
        weights = np.array([a, 1 - a])
        weighted_ongoing = np.sum(self.values.iloc[-2:] * weights)
        return weighted_ongoing


class Params(Enum):
    W_SIZE = 'W_SIZE'

    

