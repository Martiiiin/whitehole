import numpy as np

from common.enumerations import Signal
from indicator.macdh import MACDH
from trading_signal.detector import OpenSignalDetector


class MacdDetector(OpenSignalDetector):
    def __init__(self, macd: MACDH):
        super().__init__()
        self._macd = macd

    def scan(self) -> Signal:
        last2 = self._macd.values.iloc[-2:]
        deltalast2 = np.diff(last2)

        if deltalast2[-1] < 0:
            return Signal.SELL
        if deltalast2[-1] > 0:
            return Signal.BUY

        return Signal.NONE
