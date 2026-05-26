# Analytics
import pandas as pd

# AlgoTrading
from common.chart import Chart
from indicator.indicator import Indicator
from custommath.sma_operation import compute_SMA
from common.enumerations import BarPriceType

# Utils
from common.logger_factory import LoggerFactory


logger = LoggerFactory.get_logger('Stochastic')


class StochasticBuilder:
    def __init__(self):
        self._chart = None
        self._period = None
        self._smoothing_win_size = 3

    def set_chart(self, chart: Chart):
        self._chart = chart
        return self

    def set_period(self, period: int):
        self._period = period
        return self

    def set_pctg_D_period(self, period: int):
        self._smoothing_win_size = period
        return self

    def build(self):
        if self._chart is None:
            logger.error('A chart must be assigned for the Stochastic to operate on')
            return
        if self._period is None:
            logger.error('A period must be assigned for the Stochastic')
            return
        if self._smoothing_win_size is None:
            logger.error('A period must be set for the smoothing window of %D')
            return
        if self._chart.extension_size < self._period:
            logger.error('The chart must have an extension_size of at least the period of the Stochastic')
            return
        return Stochastic(self)

    @property
    def chart(self):
        return self._chart

    @property
    def period(self):
        return self._period

    @property
    def smoothing_win_size(self):
        return self._smoothing_win_size


class Stochastic(Indicator):

    def __init__(self, builder: StochasticBuilder):
        super().__init__(builder.chart)
        self._chart = builder.chart
        self._period = builder.period

        self._smoothing_avg_win_size = builder.smoothing_win_size
        self._required_extension_size = self._period + self._smoothing_avg_win_size - 2

    @property
    def values(self) -> pd.Series:
        if not self._chart_has_changed():
            return self._data
        # Lowest and highest price for the last period for each bar 
        L_period = self._chart.get_prices_with_extension(BarPriceType.LOW,
                                                         self._required_extension_size).rolling(self._period).min()
        H_period = self._chart.get_prices_with_extension(BarPriceType.HIGH,
                                                         self._required_extension_size).rolling(self._period).max()
        C = self._chart.get_prices_with_extension(BarPriceType.CLOSE, extension_size=self._required_extension_size)

        pctg_K = (C - L_period) / (H_period - L_period) * 100  # Fast Stochastic

        self._data = compute_SMA(pctg_K[self._period-1:], self._smoothing_avg_win_size)  # Slow Stochastic

        return self._data

    @property
    def period(self):
        return self._period
