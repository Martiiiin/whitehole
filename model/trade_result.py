from typing import Optional

from common.enumerations import TradeRetcode
from model.position import Position


class PlatformResponse:
    _retcode: TradeRetcode
    _order_ticket: Optional[int]
    _price: Optional[float]
    _bid: Optional[float]
    _ask: Optional[float]
    _comment: Optional[str]

    def __init__(self, retcode: TradeRetcode,
                 order_ticket: int = None,
                 price: float = None,
                 bid: float = None,
                 ask: float = None,
                 comment: str = None):
        """ Models the response of the trading platform when doing some operation """
        self._retcode = retcode
        self._order_ticket = order_ticket
        self._price = price
        self._bid = bid
        self._ask = ask
        self._comment = comment

    @property
    def retcode(self):
        return self._retcode

    @property
    def order_ticket(self):
        return self._order_ticket

    @property
    def price(self):
        return self._price

    @property
    def bid(self):
        return self._bid

    @property
    def ask(self):
        return self._ask

    @property
    def comment(self):
        return self._comment

    def __repr__(self):
        return ('TradeResult: retcode: {}, ticket: {}, price: {}, ask: {}, bid: {}, comment: {}'
                .format(self.retcode.name, self.order_ticket, self.price, self.ask, self.bid, self.comment))


class MarketActionResponse:
    _platform_response: PlatformResponse
    _position: Optional[Position]

    def __init__(self, platform_response: PlatformResponse, position: Optional[Position] = None):
        """ Models the response of a MarketService. Contains both the trading platform response and the Position
         that was created due to the user action over the Market, or the updated position if the action
         modified the latter; for example when we issue a command to change sl/tp."""
        self._platform_response = platform_response
        self._position = position

    @property
    def platform_response(self):
        return self._platform_response

    @property
    def position(self):
        return self._position
