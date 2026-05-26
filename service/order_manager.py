from enum import Enum, auto
from typing import Optional
from common.logger_factory import LoggerFactory
from common.enumerations import Symbol, MarketOrderType, TradeRetcode
from model.position import Position
from model.tick import Tick
from service.marketservice import MarketService
from service.order_placer import OrderEngine

logger = LoggerFactory.get_logger('OrderManager')


class Reason(Enum):
    ORDER_MANAGER_BUSY = auto()
    NOT_ENOUGH_MARGIN = auto()
    GENERIC_ORDER_ERROR = auto()
    PRICE_OUTSIDE_SL_TP = auto()


class OrderManagerResponse:

    def __init__(self, success, reason: Reason = None, position: Position = None, message: str = None):
        self.success = success
        self.reason = reason
        self.position = position
        self.message = message


def price_between_sl_and_tp(order_type: MarketOrderType, sl: float, tp: float, tick: Tick):
    if order_type is MarketOrderType.BUY:
        return sl <= tick.bid <= tp

    return sl >= tick.ask >= tp


class OrderManager:

    def __init__(self, service: MarketService, order_engine: Optional[OrderEngine] = None):

        if order_engine is None:
            self._order_engine = service
        else:
            self._order_engine = order_engine

        self._market_service = service

        self._busy = False

    def place_market_order(self, symbol: Symbol, order_type: MarketOrderType, volume: float, sl: float, tp: float):

        if self.busy:
            return OrderManagerResponse(False, Reason.ORDER_MANAGER_BUSY, message='Order manager busy')
        self.set_busy()

        # Check whether the account has enough founds or not
        free_margin = self._market_service.get_free_margin()
        last_tick = self._market_service.get_last_tick(symbol)

        if not price_between_sl_and_tp(order_type=order_type, sl=sl, tp=tp, tick=last_tick):
            self.set_idle()
            return OrderManagerResponse(False, Reason.PRICE_OUTSIDE_SL_TP, message='Price outside sl and tp')

        required_margin = self._market_service.get_required_margin(order_type,
                                                                   symbol, volume,
                                                                   last_tick.ask,
                                                                   last_tick.bid)
        if free_margin < required_margin:
            self.set_idle()
            return OrderManagerResponse(False, Reason.NOT_ENOUGH_MARGIN)

        action_result = self._order_engine.place_market_order(symbol, order_type, volume, sl, tp)
        if action_result.platform_response.retcode != TradeRetcode.DONE:
            self.set_idle()
            return OrderManagerResponse(False, Reason.GENERIC_ORDER_ERROR,
                                        message=action_result.platform_response.comment)

        position = action_result.position
        result = OrderManagerResponse(True, position=position, message=action_result.platform_response.comment)

        self.set_idle()

        return result

    def close_position(self, position: Position):

        action_result = self._order_engine.close_position(position)
        if action_result.platform_response.retcode != TradeRetcode.DONE:
            return OrderManagerResponse(False, Reason.GENERIC_ORDER_ERROR,
                                        message=action_result.platform_response.comment)

        return OrderManagerResponse(True, position=action_result.position,
                                    message='Position for symbol {} has been closed'.format(position.symbol.name))

    def refresh_position(self, position: Position) -> Position:
        return self._order_engine.refresh_position(position)

    def change_open_order_sl_tp(self, position: Position, sl: float, tp: float) -> OrderManagerResponse:
        result = self._market_service.change_sl_tp(position, sl, tp)
        if result.platform_response.retcode != TradeRetcode.DONE:
            return OrderManagerResponse(False, Reason.GENERIC_ORDER_ERROR, message=result.platform_response.comment)

        return OrderManagerResponse(True, position=result.position, message=result.platform_response.comment)

    def check_position_profit(self, order: Position) -> float:

        return self._market_service.check_position_profit(order)

    def check_position_is_active(self, order: Position):

        return self._market_service.check_position_is_active(order)

    def get_last_tick_for_symbol(self, symbol: Symbol) -> Tick:

        return self._market_service.get_last_tick(symbol)

    @property
    def busy(self):
        return self._busy

    def set_busy(self):
        self._busy = True

    def set_idle(self):
        self._busy = False

    @property
    def service(self):
        return self._market_service
