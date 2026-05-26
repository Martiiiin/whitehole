import pandas as pd
from common.logger_factory import LoggerFactory

from common.enumerations import Symbol, TimeFrame, BarPriceType
from model.tick import Tick
from service.marketservice import MarketDataService

logger = LoggerFactory.get_logger('Chart')


class Chart:
    def __init__(self, service: MarketDataService, symbol: Symbol, time_frame: TimeFrame, extension_size: int):
        """
        Represents a chart for a specific symbol and timeframe.
        service -> The service from which to get the data
        extension_size: The number of bars in excess to get. Necessary for certain indicator like the EMA
        """
        self._with_ongoing_bar = None
        self._market_service = service
        self._symbol = symbol
        self._time_frame = time_frame
        self._num_bars = None
        self._extension_size = extension_size
        self._extended_length = None
        self._data = None
        self._last_tick = None

    def load_if_data_is_none(self):
        """
        Loads data for the first time into this Chart.
        Internally, it calls either the update method (RealTimeChart) or load_data_from_file (HistoricChart)
        This method should also set the self._num_bars variable
        """
        pass

    @property
    def last_tick(self) -> Tick:
        return self._last_tick

    def get_prices(self, price_type: BarPriceType) -> pd.Series:
        self.load_if_data_is_none()
        return self.data[price_type.value]

    def get_prices_with_extension(self, price_type: BarPriceType, extension_size: int) -> pd.Series:
        self.load_if_data_is_none()
        num_bars_required = self._num_bars + extension_size
        return self._data[price_type.value][-num_bars_required:]

    @property
    def data(self) -> pd.DataFrame:
        if self._data is None:
            self.load_if_data_is_none()
        
        return self._data[-self._num_bars:]

    @property
    def previous_bar(self) -> pd.Series:
        return self._data.iloc[-2]

    @property
    def closing_prices(self) -> pd.Series:
        self.load_if_data_is_none()
        return self.data[BarPriceType.CLOSE.value]

    @property
    def extended_data(self):
        self.load_if_data_is_none()
        return self._data

    @property
    def extension_size(self):
        self.load_if_data_is_none()
        return self._extension_size

    @property
    def num_bars(self):
        self.load_if_data_is_none()
        return self._num_bars

    @property
    def first_bar_timestamp(self):
        self.load_if_data_is_none()
        return self._data.index[0]

    @property
    def last_bar_timestamp(self):
        self.load_if_data_is_none()
        return self._data.index[-1]

    def get_last_bar_price(self, price_type: BarPriceType):
        self.load_if_data_is_none()
        return self._data[price_type.value].iloc[-1]

    @property
    def last_bar(self) -> pd.Series:
        self.load_if_data_is_none()
        return self.data.iloc[-1]

    @property
    def with_ongoing_bar(self):
        return self._with_ongoing_bar

    @property
    def symbol(self):
        return self._symbol

    @property
    def timeframe(self):
        return self._time_frame
