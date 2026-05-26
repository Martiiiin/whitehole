from common.enumerations import Signal
from common.logger_factory import LoggerFactory
from indicator.ma import MovingAverage
from indicator.macdh import MACDH
from trading_signal.detector import OpenSignalDetector
import numpy as np

logger = LoggerFactory.get_logger('MACDTick')


class ImpulseDetector(OpenSignalDetector):

    def __init__(self, ma: MovingAverage, macdh: MACDH):
        self._ma = ma
        self._macdh = macdh

    def scan(self) -> Signal:
        macdh_slope = self._macdh.values[-1] - self._macdh.values[-2]
