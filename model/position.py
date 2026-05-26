from typing import Optional

from common.enumerations import Symbol, PositionType, PositionStatus
from common.logger_factory import LoggerFactory

logger = LoggerFactory.get_logger('Position')


class Position:
    _ticket: int
    _volume: float
    _symbol: Symbol
    _type: PositionType
    _sl: float
    _tp: float
    _status: PositionStatus
    _profit: Optional[float]

    def __init__(self, ticket: int, volume: float, symbol: Symbol,
                 position_type: PositionType, sl: float, tp: float,
                 status: PositionStatus = PositionStatus.ACTIVE,
                 profit: Optional[float] = 0):
        """ Represents a market Position. This object is immutable. When you ask for an update or change
        sl or tp, you get a new Position with the updated data """
        self._ticket = ticket
        self._symbol = symbol
        self._volume = volume
        self._type = position_type
        self._sl = sl
        self._tp = tp
        self._status = status
        self._profit = profit

    @property
    def ticket(self) -> int:
        return self._ticket

    @property
    def symbol(self) -> Symbol:
        return self._symbol

    @property
    def volume(self) -> float:
        return self._volume

    @property
    def type(self) -> PositionType:
        return self._type

    @property
    def sl(self) -> float:
        return self._sl

    @property
    def tp(self) -> float:
        return self._tp

    @property
    def status(self) -> PositionStatus:
        return self._status

    @property
    def profit(self) -> float:
        return self._profit

    @profit.setter
    def profit(self, profit: float):
        self._profit = profit

    def with_updated_status_and_profit(self, status: PositionStatus, profit: float):
        return Position(ticket=self._ticket, volume=self._volume, symbol=self._symbol, position_type=self._type,
                        sl=self._sl, tp=self._tp, status=status, profit=profit)

    def with_updated_sl_and_tp(self, sl: float, tp: float):
        return Position(ticket=self._ticket, volume=self._volume, symbol=self._symbol, position_type=self._type,
                        sl=sl, tp=tp, status=self._status, profit=self._profit)

    def __repr__(self) -> str:
        return (f'Position(type={self._type}, ticket={self._ticket}, status={self._status}'
                + (f', profit={self._profit}' if self._profit is not None else '') + ')')
