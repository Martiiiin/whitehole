from common.enumerations import Signal
from indicator.macdh import MACDH, Season
from indicator.stochastic import Stochastic
from trading_signal.detector import OpenSignalDetector

import numpy as np


class StochasticLevelDetector(OpenSignalDetector):
    """ Your classic Stochastic level detector. Signals are emmited when indicator rises above the overbought level
    or falls beneath the oversold_level """

    def __init__(self, stochastic: Stochastic, overbought_level=0.8, oversold_level=0.2):
        self._stochastic = stochastic
        self._overbought_level = overbought_level
        self._oversold_level = oversold_level

    def scan(self) -> Signal:
        current_value = self._stochastic.values[-1]

        if current_value >= self._overbought_level:
            return Signal.SELL

        if current_value <= self._oversold_level:
            return Signal.BUY

        return Signal.NONE


class DelayedStochasticMacdhInversion(OpenSignalDetector):
    """ Convines Stochastic with MACD to provide signals that are more resilient against false marker inversions """

    def __init__(self, stochastic: Stochastic, macdh: MACDH,
                 overbought_level=0.8, oversold_level=0.2, stochastic_delay=3):
        self._stochastic = stochastic
        self._macdh = macdh
        self._overbought_level = overbought_level
        self._oversold_level = oversold_level
        self._stochastic_delay = stochastic_delay

    def scan(self) -> Signal:
        stochastic_last_values = self._stochastic.values.iloc[-self._stochastic_delay:].to_numpy()

        oversold = np.sum(stochastic_last_values <= self._oversold_level) >= 1
        overbought = np.sum(stochastic_last_values >= self._overbought_level) >= 1

        if overbought and oversold:
            return Signal.NONE

        macd_season = self._macdh.double_season

        if overbought and macd_season is Season.AUTUMM:
            return Signal.SELL

        if oversold and macd_season is Season.SPRING:
            return Signal.BUY

        return Signal.NONE
