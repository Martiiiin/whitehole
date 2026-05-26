import time

from common.logger_factory import LoggerFactory

from common.chart import Chart
from common.enumerations import Symbol, TimeFrame
from service.marketservice import MarketService

logger = LoggerFactory.get_logger('Chart')


class RealTimeChart(Chart):
    def __init__(self, service: MarketService, symbol: Symbol, time_frame: TimeFrame, num_bars: int,
                 extension_size: int, with_ongoing_bar=True):
        """
        Represents a chart for a specific symbol and timeframe.
        num_bars: The number of bars you have access to in this chart
        extension_size: The number of bars in excess to get. Necessary for certain indicator like the EMA
        """
        super().__init__(service, symbol, time_frame, extension_size)
        self._num_bars = num_bars
        self._extended_length = self._num_bars + self._extension_size
        self._with_ongoing_bar = with_ongoing_bar
        self.last_polled_timestamp = None
        self._data = None
        self._last_tick = None

    def update(self):
        """
        Gets the last n bars for this chart
        """
        if self._with_ongoing_bar:
            self._data = self._market_service.get_last_bars(self._symbol, self._time_frame, self._extended_length)
            self._last_tick = self._market_service.get_last_tick(self._symbol)
        else:
            # Get one bar more from the service, but ignore the last one (ongoing)
            self._data = self._market_service.get_last_bars(self._symbol, self._time_frame,
                                                            self._extended_length + 1)[:-1]
        self.last_polled_timestamp = int(time.time())

    @property
    def next_bar_timestamp(self):
        return self.last_polled_timestamp + self._time_frame.duration_as_seconds_timestamp  # TODO Fix

    def load_if_data_is_none(self):
        if self._data is None:
            self.update()
