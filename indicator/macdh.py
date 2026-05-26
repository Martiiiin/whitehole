from enum import Enum, auto

# Analytics

# AlgoTrading
import numpy as np

from common.chart import Chart
from custommath.ma import compute_smma
from indicator.indicator import Indicator
from common.enumerations import BarPriceType

# Utils
from common.logger_factory import LoggerFactory


logger = LoggerFactory.get_logger('MACDH')


class MACDHBuilder:

    def __init__(self):
        self._chart = None
        self._price_type = None
        self._MACD_short_period = None
        self._MACD_long_period = None
        self._signal_period = None

    def set_chart(self, chart: Chart):
        self._chart = chart
        return self

    def set_price_type(self, price_type: BarPriceType):
        self._price_type = price_type
        return self

    def set_MACD_short_period(self, MACD_short_period: int):
        self._MACD_short_period = MACD_short_period
        return self

    def set_MACD_long_period(self, MACD_long_period: int):
        self._MACD_long_period = MACD_long_period
        return self

    def set_signal_period(self, signal_period: int):
        self._signal_period = signal_period
        return self

    def build(self):
        if self._chart is None or not isinstance(self._chart, Chart):
            logger.error('Chart must be set')
            return None
        if self._price_type is None:
            logger.error('price_type must be set')
            return None
        if self._MACD_short_period is None:
            logger.error('MACD_short_period must be set')
            return None
        if self._MACD_long_period is None:
            logger.error('MACD_long_period must be set')
            return None
        if self._signal_period is None:
            logger.error('signal_period must be set')
            return None
        if self._MACD_short_period > self._MACD_long_period:
            logger.error('MACD_long_period must be longer than MACD_short_period')
            return None
        if self._MACD_long_period + self._signal_period > self._chart.extension_size:
            logger.error('The provided Chart must have an extension of at least MACD_long_period + signal_period')
            return None
        
        return MACDH(self)

    @property
    def chart(self):
        return self._chart

    @property
    def MACD_short_period(self):
        return self._MACD_short_period

    @property
    def MACD_long_period(self):
        return self._MACD_long_period

    @property
    def signal_period(self):
        return self._signal_period

    @property
    def price_type(self):
        return self._price_type


class Season(Enum):
    SUMMER = auto()
    AUTUMM = auto()
    WINTER = auto()
    SPRING = auto()
    UNDEFINED = auto()

    @staticmethod
    def from_macdh_last_value_and_slope(macdh_last_value, macdh_slope):
        if macdh_last_value > 0 and macdh_slope > 0:
            return Season.SUMMER
        if macdh_last_value > 0 and macdh_slope < 0:
            return Season.AUTUMM
        if macdh_last_value < 0 and macdh_slope < 0:
            return Season.WINTER
        if macdh_last_value < 0 and macdh_slope > 0:
            return Season.SPRING

        return Season.UNDEFINED


class MACDH(Indicator):

    def __init__(self, builder: MACDHBuilder):
        super().__init__(builder.chart)
        self._MACD_short_period = builder.MACD_short_period
        self._MACD_long_period = builder.MACD_long_period
        self._signal_period = builder.signal_period
        self._price_type = builder.price_type
        self._num_bars_required = builder.chart.num_bars + builder.MACD_long_period + builder.signal_period - 1

    @property
    def values(self):
        if not self._chart_has_changed():
            return self._data
        X = self._chart.extended_data[self._price_type.value][-self._num_bars_required:]
        MACD_short = compute_smma(X, period=self._MACD_short_period)
        MACD_long = compute_smma(X, period=self._MACD_long_period)
        MACD = MACD_short[self._MACD_long_period - self._MACD_short_period:] - MACD_long
        signal = compute_smma(MACD, period=self._signal_period)
        self._data = MACD[self._signal_period:] - signal
        return self._data

    @property
    def season(self):
        last_value = self.values.iloc[-1]
        slope = last_value - self.values.iloc[-2]

        return Season.from_macdh_last_value_and_slope(macdh_last_value=last_value, macdh_slope=slope)

    @property
    def double_season(self):
        last_3_values = self.values.iloc[-3:].to_numpy()
        last_2_slopes = np.diff(last_3_values)

        previous_season = Season.from_macdh_last_value_and_slope(macdh_last_value=last_3_values[-2],
                                                                 macdh_slope=last_2_slopes[-2])
        current_season = Season.from_macdh_last_value_and_slope(macdh_last_value=last_3_values[-1],
                                                                macdh_slope=last_2_slopes[-1])

        if previous_season is current_season:
            return current_season

        return Season.UNDEFINED


class Params(Enum):
    ST_W_SIZE = 'ST_W_SIZE'
    LT_W_SIZE = 'LT_W_SIZE'
    SIGNAL_W_SIZE = 'SIGNAL_W_SIZE'

    



        



