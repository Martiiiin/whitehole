import time
import pandas as pd
from common.logger_factory import LoggerFactory
from chart import Chart
from enumerations import Symbol, TimeFrame

logger = LoggerFactory.get_logger('Chart')


HEADER = ['time', 'open', 'high', 'low', 'close', 'tick_volume', 'spread', 'real_volume']


class HistoricalChart(Chart):
    def __init__(self, symbol: Symbol, time_frame: TimeFrame, extension_size: int):
        """
        Represents a chart for a specific symbol and timeframe.
        extension_size: The number of bars in excess to get. Necessary for certain indicator like the EMA
        The num_bars for the interval of interest is inferred from the loaded data (total_bars - extension_size)
        """
        super().__init__(symbol, time_frame, extension_size)
        self._extension_size = extension_size
        # self._extended_length = self._num_bars + self._extension_size
        self._data = None

    def load_from_file(self, file_path: str):
        """
        The data must have the following headers and pattern:
        HEADERS -> time,open,high,low,close,tick_volume,spread,real_volume
        {BarBeginTime:yyyy-MM-dd HH\:mm\:ss},{Open},{High},{Low},{Close},{BarTickCount},{BarMaxSpreadInt},{BarTickCount}
        """
        logger.info('Ingesting data from {}'.format(file_path))
        try:
            self._data = pd.read_csv(file_path, index_col='time')
            self._data.index = list(map(lambda x: int(time.mktime(time.strptime(x, '%Y-%m-%d %H:%M:%S'))), self._data.index))
            self._num_bars = self._data.shape[0] - self._extension_size # Required for data @property
        except Exception as e:
            logger.warn('There was a problem trying to load historical data from {}: e'.format(file_path))

    def load_if_data_is_none(self):
        if self._data is None:
            self.load_from_file()