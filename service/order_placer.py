from abc import ABC, abstractmethod
from symtable import Symbol

from common.enumerations import MarketOrderType
from model.position import Position
from model.trade_result import MarketActionResponse


class OrderEngine(ABC):
    """ An OrderEngine allows to issue orders to the market, to open and close positions """

    @abstractmethod
    def place_market_order(self, symbol: Symbol, order_type: MarketOrderType,
                           volume: float, sl: float, tp: float) -> MarketActionResponse:
        """ Places a market order, returning an action response with the opened position """

    @abstractmethod
    def close_position(self, position: Position) -> MarketActionResponse:
        """ Closes a specified position. Returns an action response with the updated position """

    @abstractmethod
    def refresh_position(self, position: Position) -> Position:
        """ Refreses a position updating its data as its reflected by the market """
