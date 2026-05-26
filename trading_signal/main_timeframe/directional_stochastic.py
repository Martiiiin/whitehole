import numpy as np
from common.chart import Chart
from indicator.ema import EMA
from indicator.directional import Directional
from indicator.stochastic import Stochastic
from common.enumerations import Signal

# Utils
from common.logger_factory import LoggerFactory
from trading_signal.detector import OpenSignalDetector

logger = LoggerFactory.get_logger('DirectionalStochastic')


class DirectionalStochasticDetector(OpenSignalDetector):

    def __init__(self, chart: Chart, directional: Directional, stochastic: Stochastic):
        """
        IMPORTANT: The indicator should use the consolidated values (finished bars) of the chart, never the ongoing
        The trading_signal computation is divided in two phases:
        PHASE 1 -> Check ADX and compares it to a threshold (adx_uth, adx_lth) if ADX between adx_lth and adx_uth, return Signal.NONE
            If ADX > adx_uth -> Issue a BUY trading_signal when DI_p > DI_m
                                Issue a SELL trading_signal when DI_p < DI_m
            if ADX < adx_lth -> Issue a BUY trading_signal when Stochastic < 30
                                Issue a SELL trading_signal when Stochastic > 70

        """
        super().__init__()
        self._chart = chart
        self._directional = directional
        self._stochastic = stochastic

    def scan(self) -> Signal:
        # ALWAYS use the consolidated data of the indicator
        offset = int(self._chart.with_ongoing_bar)
        # Thresholds
        adx_uth = 0.40  # Upper threshold of ADX, up there trade using Directional
        adx_lth = 0.20  # Lower threshold of ADX, down there trade using Stochastic

        stochastic_uth = 85  # Upper threshold for Stochastic
        stochastic_lth = 15  # Lower threshold for Stochastic

        directional_last_value = self._directional.values.iloc[-(1 + offset)]
        adx = directional_last_value.loc['ADX']
        di_p = directional_last_value['DI_p']
        di_m = directional_last_value['DI_m']

        stochastic_last_value = self._stochastic.values.iloc[-(1 + offset)]

        if adx > adx_uth:
            if di_p > di_m:
                return Signal.BUY
            if di_p < di_m:
                return Signal.SELL

        if adx < adx_lth:
            if stochastic_last_value < stochastic_lth:
                return Signal.BUY
            if stochastic_last_value > stochastic_uth:
                return Signal.SELL

        return Signal.NONE
