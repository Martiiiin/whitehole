import numpy as np

from common.enumerations import Signal
from indicator.rsi import RSI
from trading_signal.detector import OpenSignalDetector


class RsiLevelDetector(OpenSignalDetector):
    def __init__(self, rsi: RSI, overbought_level=70, oversold_level=30):
        super().__init__()
        self._rsi = rsi
        self._overbought_level = overbought_level
        self._oversold_level = oversold_level

    def scan(self) -> Signal:
        rsi_last_value = self._rsi.values.iloc[-1]
        if rsi_last_value >= self._overbought_level:
            return Signal.SELL
        elif rsi_last_value <= self._oversold_level:
            return Signal.BUY
        else:
            return Signal.NONE
