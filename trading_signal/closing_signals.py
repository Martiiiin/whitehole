import numpy as np
from indicator.ema import EMA
from indicator.macdh import MACDH
from common.enumerations import MarketOrderType, PositionType
from indicator.rsi import RSI
from indicator.stochastic import Stochastic
from trading_signal.detector import CloseSignalDetector


class StochasticInflexionCloseDetector(CloseSignalDetector):

    def __init__(self, stochastic: Stochastic, overbought_level=0.8, oversold_level=0.2):
        self._stochastic = stochastic
        self._overbought_level = overbought_level
        self._oversold_level = oversold_level

    def should_close(self, position_type: PositionType) -> bool:
        last_3_values = self._stochastic.values.iloc[-3:].to_numpy()
        last_2_slopes = np.diff(last_3_values)

        if position_type is PositionType.LONG:
            overbought = np.sum(last_3_values > self._overbought_level) >= 1

            return overbought and last_2_slopes[-2] < 0 and last_2_slopes[-1] < 0

        if position_type is PositionType.SHORT:
            oversold = np.sum(last_3_values < self._oversold_level) >= 1

            return oversold and last_2_slopes[-2] > 0 and last_2_slopes[-1] > 0

        return False


class MainMacdSlopeCloseDetector(CloseSignalDetector):
    def __init__(self, main_macd: MACDH):
        super().__init__()
        self._main_macd = main_macd

    def should_close(self, current_pos_type: PositionType) -> bool:  # TODO Base on PositionType
        main_mach_values = self._main_macd.values[-3:]
        main_macd_slope = np.diff(main_mach_values)
        if current_pos_type == PositionType.LONG:
            return main_macd_slope[-2] > 0 and main_macd_slope[-1] < 0
        else:
            return main_macd_slope[-2] < 0 and main_macd_slope[-1] > 0


class MainEmaSlopeCloseDetector(CloseSignalDetector):
    def __init__(self, main_ema: EMA):
        super().__init__()
        self._main_ema = main_ema

    def should_close(self, current_pos_type: PositionType) -> bool:
        mes = np.mean(np.diff(self._main_ema.values[-3:]))
        if current_pos_type == PositionType.LONG:
            return mes < 0
        else:
            return mes > 0


class RefEmaSlopeDivergenceCloseDetector(CloseSignalDetector):
    def __init__(self, ref_ema: EMA, win_size=5):
        super().__init__()
        self._ref_ema = ref_ema
        self._win_size = win_size

    def should_close(self, current_pos_type: PositionType) -> bool:
        ref_ema_values = self._ref_ema.values.iloc[-self._win_size + 1:]
        ref_ema_derivative = np.diff(ref_ema_values)
        ref_ema_derivative_avg = np.mean(ref_ema_derivative)

        if current_pos_type == PositionType.BUY:
            return ref_ema_derivative_avg > ref_ema_derivative[-1]
        if current_pos_type == PositionType.SELL:
            return ref_ema_derivative_avg < ref_ema_derivative[-1]


class EmaDerivativeInflexionCloseDetector(CloseSignalDetector):
    def __init__(self, main_ema: EMA):
        super().__init__()
        self._main_ema = main_ema

    def should_close(self, current_pos_type: PositionType) -> bool:
        main_ema_values = self._main_ema.values
        main_ema_derivative = np.diff(main_ema_values)
        main_ema_2nd_derivative = np.diff(main_ema_derivative)

        indx_2nd_derivative_positive = main_ema_2nd_derivative > 0
        indx_2nd_derivative_negative = main_ema_2nd_derivative < 0
        main_ema_positive_2nd_derivative_avg = (np.mean(main_ema_2nd_derivative[indx_2nd_derivative_positive])
                                                if len(indx_2nd_derivative_positive) > 0 else 0.0)
        main_ema_negative_2nd_derivative_avg = (np.mean(main_ema_2nd_derivative[indx_2nd_derivative_negative])
                                                if len(indx_2nd_derivative_negative) > 0 else 0.0)

        if current_pos_type == PositionType.SELL:
            return main_ema_2nd_derivative[-1] > main_ema_positive_2nd_derivative_avg

        if current_pos_type == PositionType.BUY:
            return main_ema_2nd_derivative[-1] < main_ema_negative_2nd_derivative_avg


class RsiLevelCloseDetector(CloseSignalDetector):
    def __init__(self, rsi: RSI, overbought_level=70, oversold_level=30):
        super().__init__()
        self._rsi = rsi
        self._overbought_level = overbought_level
        self._oversold_level = oversold_level

    def should_close(self, current_pos_type: PositionType) -> bool:
        rsi_last_value = self._rsi.values.iloc[-1]
        return (current_pos_type == PositionType.LONG and rsi_last_value >= self._overbought_level
                or current_pos_type == PositionType.SHORT and rsi_last_value <= self._oversold_level)


class RsiInflexionCloseDetector(CloseSignalDetector):
    def __init__(self, rsi: RSI, oversold=40, overbought=60, streak=2):
        super().__init__()
        self._rsi = rsi
        self._oversold = oversold
        self._overbought = overbought

    def should_close(self, position_type: PositionType) -> bool:
        return False
        # last3 = self._rsi.values.iloc[-3:].to_numpy()
        # last_value = last3[-1]
        # deltalast3 = np.diff(last3)
        # if position_type == PositionType.SHORT:
        #     return deltalast3[0] > 0 and deltalast3[1] > 0 and last_value < self._overbought
        # if position_type == PositionType.LONG:
        #     return deltalast3[0] < 0 and deltalast3[1] < 0 and last_value > self._oversold
        # return False
