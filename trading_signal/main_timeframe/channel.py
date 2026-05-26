from common.enumerations import Signal, BarPriceType, PositionType
from indicator.directional import Directional
from indicator.ma import MovingAverage
from indicator.rsi import RSI
from trading_signal.detector import OpenSignalDetector, CloseSignalDetector


class ChannelDetector(OpenSignalDetector, CloseSignalDetector):
    def __init__(self, ma: MovingAverage, directional: Directional, rsi: RSI, channel_radius_atrs=1, rsi_tolerance=20,
                 close_tolerance_atrs=1):
        super().__init__()
        self._ma = ma
        self._directional = directional
        self._rsi = rsi
        self._r = channel_radius_atrs
        self._chart = ma.chart
        if rsi_tolerance > 50:
            raise ValueError('rsi_tolerance has requires to be defined between 0 and 50')
        self._overbought_th = 50 + rsi_tolerance
        self._oversold_th = 50 - rsi_tolerance
        self._close_tolerance_atrs = close_tolerance_atrs

    def scan(self) -> Signal:
        ma_snapshot = self._ma.values.iloc[-1]
        atr_snapshot = self._directional.ATR.values[-1]
        rsi_snapshot = self._rsi.values.iloc[-1]
        channel_top = ma_snapshot + self._r * atr_snapshot
        channel_bottom = ma_snapshot - self._r * atr_snapshot
        last_price = self._chart.get_last_bar_price(BarPriceType.CLOSE)
        if last_price > channel_top and rsi_snapshot > self._overbought_th:
            return Signal.SELL
        if last_price < channel_bottom and rsi_snapshot < self._oversold_th:
            return Signal.BUY
        return Signal.NONE

    def should_close(self, position_type: PositionType) -> bool:
        ma_snapshot = self._ma.values.iloc[-1]
        atr_snapshot = self._directional.ATR.values[-1]
        last_price = self._chart.get_last_bar_price(BarPriceType.CLOSE)
        if position_type == PositionType.SHORT:
            channel_top = ma_snapshot + self._r * atr_snapshot
            return last_price > channel_top + atr_snapshot * self._close_tolerance_atrs
        if position_type == PositionType.LONG:
            channel_bottom = ma_snapshot - self._r * atr_snapshot
            return last_price < channel_bottom - atr_snapshot * self._close_tolerance_atrs
