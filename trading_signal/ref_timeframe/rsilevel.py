from common.enumerations import Signal, BarPriceType
from figures.extremes import ExtremeLevelsDetector
from indicator.ma import MovingAverage
from indicator.rsi import RSI
from trading_signal.detector import OpenSignalDetector


class RsiTendencyDetector(OpenSignalDetector):
    def __init__(self, rsi: RSI, ma: MovingAverage, overbought_level=70, oversold_level=30, d=5):
        super().__init__()
        self._chart = rsi.chart
        self._rsi = rsi
        self._overbought_level = overbought_level
        self._oversold_level = oversold_level
        self._d = d
        self._extremes_detector = ExtremeLevelsDetector(ma, tolerance=1)

    def scan(self) -> Signal:
        rsi_last_level = self._rsi.values.iloc[-1]
        last_price = self._chart.get_last_bar_price(BarPriceType.CLOSE)
        # TODO: Dodge turning points
        if 50 - self._d > rsi_last_level and not self._extremes_detector.is_price_at_support(last_price):
            return Signal.SELL
        if 50 + self._d < rsi_last_level and not self._extremes_detector.is_price_at_resistance(last_price):
            return Signal.BUY

        return Signal.NONE
