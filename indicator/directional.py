# Analytics
import pandas as pd
import numpy as np

# AlgoTrading
from common.chart import Chart
from indicator.error import IndicatorBadDefinition
from indicator.indicator import Indicator
from common.enumerations import BarPriceType

# Utils
from common.logger_factory import LoggerFactory
from custommath.ma import compute_smma

logger = LoggerFactory.get_logger('Directional')


class DirectionalBuilder:
    def __init__(self):
        self._chart = None
        self._DI_smoothing_win_period = None
        self._ADX_smoothing_win_period = None
        self._ATR_smoothing_win_period = None

    def set_chart(self, chart: Chart):
        self._chart = chart
        return self

    def set_DI_period(self, DI_smoothing_win_period: int):
        self._DI_smoothing_win_period = DI_smoothing_win_period
        return self

    def set_ADX_period(self, ADX_smoothing_win_period: int):
        self._ADX_smoothing_win_period = ADX_smoothing_win_period
        return self

    def set_ATR_period(self, ATR_smoothing_win_period: int):
        self._ATR_smoothing_win_period = ATR_smoothing_win_period
        return self

    def build(self):
        if self._chart is None:
            raise IndicatorBadDefinition('A chart must be attached to the Directional indicator')
        if self._DI_smoothing_win_period is None or self._DI_smoothing_win_period <= 1:
            raise IndicatorBadDefinition('DI smoothing window period must be set to a positive integer')
        if self._ADX_smoothing_win_period is None or self._ADX_smoothing_win_period <= 1:
            raise IndicatorBadDefinition('ADX smoohing window period must be set to a positive integer')
        if self._chart.extension_size < max(self._ADX_smoothing_win_period + self._DI_smoothing_win_period + 1,
                                            self._ATR_smoothing_win_period):
            raise IndicatorBadDefinition('For Directional, the chart must have an extension of at least '
                                         'max(self._ADX_smoothing_win_period + self._DI_smoothing_win_period - 1'
                                         ', self._ATR_smoothing_win_period - 1)')
        if self._ATR_smoothing_win_period is None or self._ATR_smoothing_win_period <= 1:
            raise IndicatorBadDefinition('ATR smoohing window period must be set to a positive integer')
        return Directional(self)

    @property
    def chart(self):
        return self._chart

    @property
    def DI_smoothing_win_period(self):
        return self._DI_smoothing_win_period

    @property
    def ADX_smoothing_win_period(self):
        return self._ADX_smoothing_win_period

    @property
    def ATR_smoothing_win_period(self):
        return self._ATR_smoothing_win_period


class Directional(Indicator):

    def __init__(self, builder: DirectionalBuilder):
        super().__init__(builder.chart)
        self._chart = builder.chart
        self._DI_smoothing_win_period = builder.DI_smoothing_win_period
        self._ADX_smoothing_win_period = builder.ADX_smoothing_win_period
        self._ATR_smoothing_win_period = builder.ATR_smoothing_win_period

        # Using SMA, with EMA -> self._ATR_smoothing_win_period
        self._required_extension_ATR = self._ATR_smoothing_win_period
        self._required_extension_ADX = self._DI_smoothing_win_period + self._ADX_smoothing_win_period + 1
        self._required_extension = max(self._required_extension_ATR, self._required_extension_ADX)
        self._num_bars_ATR = self._chart.num_bars + self._required_extension_ATR
        self._num_bars_ADX = self._chart.num_bars + self._required_extension_ADX

    @property
    def values(self) -> pd.DataFrame:
        if not self._chart_has_changed():
            return self._data

        H = self._chart.get_prices_with_extension(BarPriceType.HIGH, self._required_extension).to_numpy()
        L = self._chart.get_prices_with_extension(BarPriceType.LOW, self._required_extension).to_numpy()
        C = self._chart.get_prices_with_extension(BarPriceType.CLOSE, self._required_extension)
        indices = C.index[1:]  # Store the indices for later: from now on, work with np.ndarray
        C = C.to_numpy()

        H_0 = H[:-1]
        L_0 = L[:-1]
        C_0 = C[:-1]
        H_1 = H[1:]
        L_1 = L[1:]
        C_1 = C[1:]

        DM_0_p = H_1 - H_0
        DM_0_n = L_0 - L_1

        H0GTL1 = H_0 > L_1
        L0LTH1 = L_0 < H_1
        OLAP = np.logical_and(H0GTL1, L0LTH1)

        # Directional movement
        DM_p = np.where(np.logical_and(OLAP, np.logical_and(DM_0_p > 0, DM_0_p > DM_0_n))
                        , DM_0_p, np.where(np.logical_not(H0GTL1), C_1 - H_0, 0))
        DM_m = np.where(np.logical_and(OLAP, np.logical_and(DM_0_n > 0, DM_0_n > DM_0_p))
                        , DM_0_n, np.where(np.logical_not(L0LTH1), L_0 - C_1, 0))

        DM_p = pd.Series(DM_p, indices)
        DM_m = pd.Series(DM_m, indices)

        # True range
        indices_for_ATR = indices[-self._num_bars_ATR:]
        TR = pd.Series(np.max(np.stack((H_1 - L_1, np.abs(H_1 - C_0), np.abs(L_1 - C_0)), axis=1), axis=1),
                       index=indices)
        ATR = compute_smma(TR[-self._num_bars_ATR:], self._ATR_smoothing_win_period)

        DI_p = compute_smma(DM_p / TR, period=self._DI_smoothing_win_period)
        DI_m = compute_smma(DM_m / TR, period=self._DI_smoothing_win_period)

        DX = np.abs(DI_p - DI_m) / (DI_p + DI_m)
        ADX = compute_smma(DX, period=self._ADX_smoothing_win_period)

        self._data = pd.DataFrame({
            'DI_m': DI_m[-self._chart.num_bars:],
            'DI_p': DI_p[-self._chart.num_bars:],
            'ADX': ADX,
            'ATR': ATR
        })
        return self._data

    @property
    def DI_m(self):
        return self.values['DI_m']

    @property
    def DI_p(self):
        return self.values['DI_p']

    @property
    def ADX(self):
        return self.values['ADX']

    @property
    def ATR(self):
        return self.values['ATR']
