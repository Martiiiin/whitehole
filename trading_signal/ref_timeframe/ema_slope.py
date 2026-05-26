import numpy as np

from indicator.ma import MovingAverage
from custommath.derivative_operation import compute_derivative
from common.enumerations import Signal
from trading_signal.detector import OpenSignalDetector


class MovingAverageSimpleSlopeDetector(OpenSignalDetector):
    """
    A simple moving average detector. It fires a BUY trading_signal if slope is positive, a sell trading_signal if is negative
    and a NONE trading_signal otherwise (when MA is flat).
    """
    def __init__(self, ma: MovingAverage):
        self._ma = ma

    def scan(self) -> Signal:
        slope = np.diff(self._ma.values.iloc[-2:])[0]
        if slope > 0:
            return Signal.BUY
        if slope < 0:
            return Signal.SELL

        return Signal.NONE


class MovingAverageExpAvgSlopeDetector(OpenSignalDetector):
    """ A Moving Average Detector that computes a weighted average slope throught the sample
    by assigning the higest weight to the latest slope sample, and decreases exponentially thereafter. """

    def __init__(self, ma: MovingAverage):
        self._ma = ma
        self._coeff = None

    def scan(self) -> Signal:
        diff = np.diff(self._ma.values)
        N = len(diff)
        if self._coeff is None or len(self._coeff) != N:
            self._calculate_coefficients(N)

        weighted_avg = np.sum(self._coeff * diff)

        if weighted_avg > 0:
            return Signal.BUY

        if weighted_avg < 0:
            return Signal.SELL

        return Signal.NONE

    def _calculate_coefficients(self, N: int):
        k = np.arange(N)
        ek = np.exp(k)
        s = np.sum(ek)
        self._coeff = ek / s


class MovingAverageSlopeDetector(OpenSignalDetector):
    def __init__(self, ma: MovingAverage, min_duration: 2, max_duration: 4):
        """
        Open trading_signal detector that fires when the ma has shown a slope with a consistent sign (positive or negative)
        during a period between min_duration and max_duration. It fires only when current value is greater
        (in abs) than the avg slope for the ma (considering only the stretches with the same sign as the
        current value).
        """
        super().__init__()
        self._ma = ma
        self._min_duration = min_duration
        self._max_duration = max_duration

    def scan(self) -> Signal:
        ma_values = self._ma.values
        ma_slope = compute_derivative(ma_values)
        # (+1) To check if the streak surpasses maximum allowed
        last_stretch = ma_slope[-(self._max_duration + 1):]
        last_stretch_sign = np.where(last_stretch >= 0, 1, -1)
        streak = 1
        last_sign = last_stretch_sign[-1]
        for sign in reversed(last_stretch_sign[:-1]):
            if last_sign == sign:
                streak += 1
            else:
                break

        if not self._min_duration <= streak <= self._max_duration:
            return Signal.NONE

        if last_sign == 1:
            slope_avg = np.mean(ma_slope[ma_slope >= 0])
            return Signal.BUY if ma_slope.iloc[-1] > slope_avg else Signal.BUY

        if last_sign == -1:
            slope_avg = np.mean(ma_slope[ma_slope <= 0])
            return Signal.SELL if ma_slope.iloc[-1] < slope_avg else Signal.SELL
