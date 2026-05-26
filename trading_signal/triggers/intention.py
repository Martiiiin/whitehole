import time
from common.enumerations import Signal, Symbol
from service.marketservice import MarketService
from common.logger_factory import LoggerFactory
from service.mock_market_service import MockMarketService
from trading_signal.detector import OpenSignalDetector

logger = LoggerFactory.get_logger('IntentionDetector')


class IntentionDetector(OpenSignalDetector):

    def __init__(self, market_service: MarketService, symbol: Symbol, p_th: float = 0.5):
        self._market_service = market_service
        self._symbol = symbol
        self._p_th = p_th

    def scan(self) -> Signal:
        last_price = self._market_service.get_last_tick(self._symbol).bid
        n_ticks_down_th, n_ticks_up_th = self._count_ticks_up_and_down_threshold(last_price, 0.2, 4)
        total_ticks = n_ticks_down_th + n_ticks_up_th

        if total_ticks == 0:
            return Signal.NONE

        p_ticks_down = n_ticks_down_th / total_ticks
        p_ticks_up = n_ticks_up_th / total_ticks

        if p_ticks_up > self._p_th:
            return Signal.BUY

        if p_ticks_down > self._p_th:
            return Signal.SELL

        return Signal.NONE

    def _count_ticks_up_and_down_threshold(self, threshold: float,
                                           sampling_period_in_s: float,
                                           sampling_time: float) -> (int, int):
        """
        Counts the number of ticks of an asset up and down a specified threshold until nticks have been counted.
        """
        n_ticks_up_th = 0
        n_ticks_down_th = 0
        elapsed_time = 0
        while elapsed_time < sampling_time:
            last_price = self._market_service.get_last_tick(self._symbol).bid
            if last_price > threshold:
                n_ticks_up_th += 1
            if last_price < threshold:
                n_ticks_down_th += 1
            elapsed_time += sampling_period_in_s
            if isinstance(self._market_service, MockMarketService):
                self._market_service.advance_n_seconds(self._symbol, sampling_period_in_s)
            else:
                time.sleep(sampling_period_in_s)

        return n_ticks_down_th, n_ticks_up_th
