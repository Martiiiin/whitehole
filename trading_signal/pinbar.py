from common.chart import Chart
from common.enumerations import Signal, BarPriceType
from common.logger_factory import LoggerFactory
from indicator.ma import MovingAverage
from params import Params, ParamLabel
from trading_signal.detector import OpenSignalDetector

import pandas as pd


logger = LoggerFactory.get_logger('PinBarDetector')


class PinBarDetector(OpenSignalDetector):

    _sl: float
    _tp: float
    _target_open_price: float

    def __init__(self, chart: Chart, ma: MovingAverage, params: Params):
        self._chart = chart
        self._ma = ma
        self._top_tail_length_le = params.get_param_else(ParamLabel.TOP_TAIL_LENGTH_LE, 1)
        self._bottom_tail_length_ge = params.get_param_else(ParamLabel.BOTTOM_TAIL_LENGTH_GE, 3)
        self._tp_sl_ratio = params.get_param_else(ParamLabel.TP_SL_RATIO, 2)
        self._time_delta = pd.Timedelta(2, 'seconds')

    def scan(self) -> Signal:
        current_bar = self._chart.last_bar
        current_bar_ts = pd.Timestamp.fromtimestamp(current_bar['time'])
        current_bar_finish_ts = current_bar_ts + pd.Timedelta(1, 'minutes')
        last_tick = self._chart.last_tick
        current_ts = self._chart.last_tick.time

        if current_bar_ts <= current_ts < current_bar_ts + self._time_delta:
            target_bar = self._chart.previous_bar
            ma_value = self._ma.values.iloc[-2]
        elif current_bar_finish_ts - self._time_delta <= current_ts <= current_bar_finish_ts:
            target_bar = self._chart.last_bar
            ma_value = self._ma.values.iloc[-1]
        else:
            return Signal.NONE

        target_bar_open = target_bar[BarPriceType.OPEN.value]
        target_bar_high = target_bar[BarPriceType.HIGH.value]
        target_bar_low = target_bar[BarPriceType.LOW.value]
        target_bar_close = target_bar[BarPriceType.CLOSE.value]

        body_length = target_bar_close - target_bar_open

        if body_length > 0:
            bottom_tail_length = target_bar_open - target_bar_low
            top_tail_length = target_bar_high - target_bar_close
            if top_tail_length <= self._top_tail_length_le and bottom_tail_length >= self._bottom_tail_length_ge:
                logger.info('{} Bullish PinBar detected! Checking moving average requirements...'
                            .format(current_bar_ts))
                if target_bar_low < ma_value < (target_bar_low + bottom_tail_length / 2):
                    logger.info('MA conditions satisfied')
                    self._sl = target_bar_low
                    d_entry_sl = last_tick.ask - self._sl
                    self._target_open_price = last_tick.ask
                    self._tp = last_tick.ask + d_entry_sl * self._tp_sl_ratio
                    return Signal.BUY

        if body_length < 0:
            bottom_tail_length = target_bar_close - target_bar_low
            top_tail_length = target_bar_high - target_bar_open
            if bottom_tail_length <= self._top_tail_length_le and top_tail_length >= self._bottom_tail_length_ge:
                logger.info('{} Bearish PinBar detected! Checking moving average requirements...'
                            .format(current_bar_ts))
                if target_bar_high > ma_value > (target_bar_high - top_tail_length / 2):
                    logger.info('MA conditions satisfied')
                    self._sl = target_bar_high
                    d_entry_sl = self._sl - last_tick.bid
                    self._target_open_price = last_tick.bid
                    self._tp = last_tick.bid - d_entry_sl * self._tp_sl_ratio
                    return Signal.SELL

        return Signal.NONE

    @property
    def tp(self):
        return self._tp

    @property
    def sl(self):
        return self._sl

    @property
    def target_open_price(self):
        return self._target_open_price
