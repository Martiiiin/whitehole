import datetime
from typing import Dict, Optional

import pandas as pd

from common.enumerations import PositionType, Symbol
from model.position import Position
from model.trade_result import PlatformResponse


class Result:
    def __init__(self, won: bool, position_type: PositionType, timestamp: datetime.datetime):
        self._won = won
        self._position_type = position_type
        self._timestamp = timestamp

    def won(self):
        return self._won

    def position_type(self):
        return self._position_type

    def timestamp(self):
        return self._timestamp


class ResultTracker:
    def __init__(self, window_size: int):
        self._results = []
        self._window_size = window_size

    def add_result(self, result: Result):
        self._results.append(result)


class PaperTradeService:

    def __init__(self):
        self._positions: Dict[Symbol, Position] = {}

    def get_position_by_symbol(self, symbol: Symbol) -> Optional[Position]:
        return self._positions.get(symbol)

    def set_position(self, symbol: Symbol, position: Position):
        self._positions[symbol] = position

    def update(self, symbol: Symbol, last_bars: pd.DataFrame):
        position = self._positions.get(symbol)

        if position is None:
            raise Exception('No opened position for symbol {}'.format(symbol.name))












