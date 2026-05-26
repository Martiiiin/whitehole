import numpy as np
from enum import Enum

from indicator.ma import MovingAverage
from indicator.macdh import MACDH


class BarImpulse(Enum):
    GREEN = 0
    RED = 1
    BLUE = 2

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.name


class ImpulseSystem:
    def __init__(self, macdh: MACDH, ma: MovingAverage):
        self._macdh = macdh
        self._ma = ma

    @property
    def current(self):
        macdh_slope = np.diff(self._macdh.values.iloc[-2:])[0]
        ma_slope = np.diff(self._ma.values.iloc[-2:])[0]
        if macdh_slope > 0 and ma_slope > 0:
            return BarImpulse.GREEN
        if macdh_slope < 0 and ma_slope < 0:
            return BarImpulse.RED

        return BarImpulse.BLUE
