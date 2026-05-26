from symtable import Symbol

from typing import Dict, Optional

from common.enumerations import PositionStatus, PositionType, MarketOrderType, TradeRetcode, PositionNature
from common.logger_factory import LoggerFactory
from model.position import Position
from model.tick import Tick
from model.trade_result import PlatformResponse, MarketActionResponse
from service.marketservice import MarketService
from service.order_placer import OrderEngine

logger = LoggerFactory.get_logger('MarketAlignmentService')


class PositionContainer:
    
    def __init__(self, position: Position, nature: PositionNature, open_price: Optional[float] = None):
        """ A container that includes extra info that is not included within the Position object """
        self.position = position
        self.open_price = open_price
        self.nature = nature


class LastTradeResult:
    
    def __init__(self, position_type: PositionType, victory: bool) -> None:
        self.position_type = position_type
        self.victory = victory


class MarketAlignmentService(OrderEngine):

    def __init__(self, market_service: MarketService) -> None:
        self._market_service = market_service
        self._positions: Dict[Symbol, Optional[PositionContainer]] = {}
        self._results: Dict[Symbol, Optional[LastTradeResult]] = {}

    def place_market_order(self, symbol: Symbol, order_type: MarketOrderType, volume: float, sl: float,
                           tp: float) -> MarketActionResponse:

        if self._positions.get(symbol) is not None:
            platform_response = PlatformResponse(retcode=TradeRetcode.ERROR,
                                                 comment=f'There is already an open position on {symbol}')
            return MarketActionResponse(platform_response)

        if self._should_do_real_trade(symbol, order_type):
            logger.info(f'REAL TRADE: {order_type} {volume} lots of {symbol}, sl: {sl}, tp: {tp}')
            platform_response = self._market_service.place_market_order(symbol, order_type, volume, sl, tp)
            self._positions[symbol] = PositionContainer(platform_response.position, nature=PositionNature.REAL)
            return platform_response

        logger.info(f'PAPER TRADE: {order_type} {volume} lots of {symbol}, sl: {sl}, tp: {tp}')
        position_type = PositionType.from_market_order_type(order_type)
        position = Position(0, volume, symbol=symbol, position_type=position_type, sl=sl, tp=tp)
        last_tick = self._market_service.get_last_tick(symbol)
        open_price = last_tick.ask if position_type is PositionType.LONG else last_tick.bid

        platform_response = PlatformResponse(retcode=TradeRetcode.DONE, order_ticket=-1, comment='Paper trade')

        self._positions[symbol] = PositionContainer(position=position,
                                                    nature=PositionNature.PAPER,
                                                    open_price=open_price)

        return MarketActionResponse(platform_response=platform_response, position=position)

    def close_position(self, position: Position) -> MarketActionResponse:
        container = self._positions.get(position.symbol)
        if container is None:
            return MarketActionResponse(PlatformResponse(TradeRetcode.ERROR))

        if container.nature is PositionNature.REAL:
            market_action_response = self._market_service.close_position(container.position)
            refreshed_position = market_action_response.position
        else:
            last_tick = self._market_service.get_last_tick(position.symbol)

            position_profit = MarketAlignmentService._get_paper_position_profit(position=position,
                                                                                open_price=container.open_price,
                                                                                last_tick=last_tick)

            refreshed_position = position.with_updated_status_and_profit(status=PositionStatus.CLOSE,
                                                                         profit=position_profit)
            platform_response = PlatformResponse(TradeRetcode.DONE)
            market_action_response = MarketActionResponse(platform_response=platform_response,
                                                          position=refreshed_position)

        victory = refreshed_position.profit > 0

        logger.info(f'Closing {container.position.type} position on {container.position.symbol} with ' +
                    ('victory' if victory else 'defeat'))

        self._results[position.symbol] = LastTradeResult(position_type=position.type,
                                                         victory=victory)
        self._positions[position.symbol] = None

        return market_action_response

    def _should_do_real_trade(self, symbol: Symbol, order_type: MarketOrderType):
        last_trade_result = self._results.get(symbol)

        if last_trade_result is None:
            return False

        if last_trade_result.victory:
            return True

        desired_position = PositionType.from_market_order_type(order_type)
        return desired_position is not last_trade_result.position_type

    def refresh_position(self, position: Position) -> Position:
        if position.status is PositionStatus.CLOSE:
            return position

        container = self._positions.get(position.symbol)

        if container.nature is PositionNature.REAL:
            container.position = self._market_service.refresh_position(container.position)
        else:
            container.position = self._get_updated_paper_position(container.position, container.open_price)

        if container.position.status is PositionStatus.CLOSE:
            victory = container.position.profit > 0
            self._results[position.symbol] = LastTradeResult(container.position.type, victory)
            self._positions[position.symbol] = None
            logger.info(f'{container.nature} position on {container.position.symbol} has been closed with ' +
                        ('victory' if victory else 'defeat'))

        return container.position

    @staticmethod
    def _get_paper_position_profit(position: Position, open_price: float, last_tick: Tick):
        if position.type is PositionType.LONG:
            return (last_tick.bid - open_price) * position.volume * 100000

        return (open_price - last_tick.ask) * position.volume * 100000

    @staticmethod
    def _get_paper_position_status(position: Position, last_tick: Tick):

        if position.type is PositionType.LONG and (position.sl > last_tick.bid or position.tp < last_tick.bid):
            return PositionStatus.CLOSE

        if position.type is PositionType.SHORT and (position.sl < last_tick.ask or position.tp > last_tick.ask):
            return PositionStatus.CLOSE

        return PositionStatus.ACTIVE

    def _get_updated_paper_position(self, position: Position, open_price: float) -> Position:

        last_tick = self._market_service.get_last_tick(position.symbol)
        position_profit = MarketAlignmentService._get_paper_position_profit(position=position,
                                                                            open_price=open_price,
                                                                            last_tick=last_tick)
        position_status = MarketAlignmentService._get_paper_position_status(position=position,
                                                                            last_tick=last_tick)

        return position.with_updated_status_and_profit(position_status, position_profit)
