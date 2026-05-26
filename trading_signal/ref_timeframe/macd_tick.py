import numpy as np

from common.logger_factory import LoggerFactory
from indicator.ema import EMA
from indicator.macdh import MACDH, Season
from common.enumerations import Signal
from trading_signal.detector import OpenSignalDetector


logger = LoggerFactory.get_logger('MACDTick')


class MACDHSeasonDetector(OpenSignalDetector):

    def __init__(self, macdh: MACDH):
        """
        Returns a BUY trading_signal when MACD is on SPRING, a SELL trading_signal when MACD is on AUTUMM and
        a NONE trading_signal otherwise.
        """
        super().__init__()
        self._ref_macd = macdh

    def scan(self) -> Signal:
        season = self._ref_macd.season
        if season is Season.SPRING:
            return Signal.BUY
        if season is Season.AUTUMM:
            return Signal.SELL
        return Signal.NONE


class MACDHSlopeDetector(OpenSignalDetector):

    def __init__(self, macdh: MACDH):
        self._macdh = macdh

    def scan(self) -> Signal:
        slope = self._macdh.values.iloc[-1] - self._macdh.values.iloc[-2]

        if slope > 0:
            return Signal.BUY

        if slope < 0:
            return Signal.SELL

        return Signal.NONE


class EMAAvgDetector(OpenSignalDetector):
    """
    Returns a buy trading_signal when the mean of the ema accross last bars is positive, sell if its negative
    """
    def __init__(self, ref_ema: EMA, nbars=10):
        super().__init__()
        self._ref_ema = ref_ema
        self._nbars = nbars

    def scan(self) -> Signal:
        ema_last_nbars = self._ref_ema.values.iloc[-self._nbars:]
        ema_avg = np.mean(ema_last_nbars)

        if ema_avg > 0:
            return Signal.BUY
        if ema_avg < 0:
            return Signal.SELL

        return Signal.NONE
