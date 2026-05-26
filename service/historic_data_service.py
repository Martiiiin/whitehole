from typing import Dict

import pandas as pd
from common.enumerations import Symbol, TimeFrame
from service.errors import DataNotLoadedError
from service.models.container import SymbolDataContainer

from common.logger_factory import LoggerFactory

logger = LoggerFactory.get_logger('HistoricDataService')


class HistoricDataService:

    def __init__(self, bars_per_timeframe: Dict[TimeFrame, int]):
        """
        Provides methods to emulate the markets and perform back testing.
        account_currency -> The currency used for your simulated account.
        initial_capital -> The initial capital of your ficticious account
        start -> starting datetime. If left undefined, starts from the latest datetime in the dataset.

        """
        self._data: Dict[Symbol, SymbolDataContainer] = {}
        self._bars_per_timeframe = bars_per_timeframe

    def get_last_bars(self, symbol: Symbol, timeframe: TimeFrame, num_bars: int):
        """
        Gets last "num_bars" bars from the starting time. It no reference time has been set, it
        autosets the starting time so that the first "num_bars" of the dataset fall right
        behind it.
        """
        if not self.symbol_has_loaded_data(symbol):
            raise DataNotLoadedError('No data has been loaded for symbol {}'.format(symbol.name))
        return self._data[symbol].get_last_bars(timeframe, num_bars)

    def load_tick_data(self, symbol: Symbol, file_path: str):
        """
        Loads historic tick data present in the file with file_path and associates the data with the symbol 'symbol'
        A reference to such data is given in the dict 'data', using the currency as the key.
        """
        logger.info('Ingesting data from {}'.format(file_path))
        try:
            # time, bid, ask
            # {Timestamp:yyyy-MM-dd HH:mm:ss.fff},{BidPrice},{AskPrice}
            data = pd.read_csv(file_path, index_col='time')
            logger.info('Data ingestion completed successfully.')
            data.index = pd.to_datetime(data.index)

            if self._data.get(symbol) is None:
                data_container = SymbolDataContainer(symbol, self._bars_per_timeframe)
                data_container.tick_data = data
                self._data[symbol] = data_container
        except AttributeError as e:
            logger.warn('There was a problem trying to load historical data from {}: {}'.format(file_path, e))

    def set_current_time_for_symbol(self, symbol: Symbol, ts: pd.Timestamp):
        self._data[symbol].current_time = ts

    def get_current_time_for_symbol(self, symbol: Symbol) -> pd.Timestamp:
        return self._data.get(symbol).current_time

    def symbol_has_loaded_data(self, symbol: Symbol) -> bool:
        """
        Returns True if the tickdata has been loaded for the specified symbol
        """
        return self._data.get(symbol) is not None

    def get_data(self, symbol: Symbol) -> SymbolDataContainer:
        """
        Returns data for the specified symbol
        """
        return self._data.get(symbol)

    def advance_one_tick(self, symbol: Symbol) -> bool:
        pass

    def get_tick_data(self, symbol: Symbol):
        if not self.symbol_has_loaded_data(symbol):
            raise DataNotLoadedError('No data has been loaded for symbol {}'.format(symbol.name))
        return self._data[symbol].tick_data

    def get_last_tick(self, symbol: Symbol):
        if not self.symbol_has_loaded_data(symbol):
            raise DataNotLoadedError('No data has been loaded for symbol {}'.format(symbol.name))
        return self._data[symbol].last_tick
