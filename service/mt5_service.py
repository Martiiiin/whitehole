from typing import Optional

import MetaTrader5 as Mt5

from common.enumerations import Symbol, MarketOrderType, PositionType, PositionStatus, TradeRetcode, TimeFrame
from common.logger_factory import LoggerFactory
from model.tick import Tick
from model.trade_request import PlaceMarketOrderBuilder, ChangeSlTpBuilder, ClosePositionRequestBuilder
from model.position import Position
from adapter.trade_request_adapter import TradeRequestAdapter
from adapter.trade_result_adapter import PlatformResponseAdapter
from model.trade_result import MarketActionResponse
from service.marketservice import MarketService

import pandas as pd
import numpy as np

logger = LoggerFactory.get_logger('MarketService')


class Mt5Service(MarketService):

    def __init__(self):
        if not Mt5.initialize():
            print("Mt5 initialization failed, error code =", Mt5.last_error())
            quit()

        self._platform = Mt5

    def get_last_bars(self, symbol: Symbol, timeframe: TimeFrame, num_bars: int) -> pd.DataFrame:
        dataframe = pd.DataFrame(self._platform.copy_rates_from_pos(symbol.name, timeframe.value, 0, num_bars))
        dataframe.index = dataframe['time']
        return dataframe

    def place_market_order(self, symbol: Symbol, order_type: MarketOrderType,
                           volume: float, sl: float, tp: float) -> MarketActionResponse:
        place_order_request = (PlaceMarketOrderBuilder()
                               .set_symbol(symbol)
                               .set_order_type(order_type)
                               .set_volume(volume)
                               .set_sl(sl)
                               .set_tp(tp)
                               .build())

        place_order_request_mql5 = TradeRequestAdapter.to_mql5(place_order_request)
        response_mql5 = self._platform.order_send(place_order_request_mql5)
        platform_response = PlatformResponseAdapter.from_mql5(response_mql5)
        position = None
        if platform_response.retcode is TradeRetcode.DONE:
            position = Position(ticket=platform_response.order_ticket,
                                volume=volume,
                                symbol=symbol,
                                position_type=PositionType.from_market_order_type(order_type),
                                sl=sl, tp=tp)

        return MarketActionResponse(platform_response=platform_response, position=position)

    def change_sl_tp(self, position: Position, sl: float, tp: float):
        builder = ChangeSlTpBuilder()

        change_sl_tp_request = (builder
                                .set_position_ticket(position.ticket)
                                .set_symbol(position.symbol)
                                .set_sl(sl)
                                .set_tp(tp)
                                .build())
        request_mql5 = TradeRequestAdapter.to_mql5(change_sl_tp_request)
        response_mql5 = self._platform.order_send(request_mql5)

        platform_response = PlatformResponseAdapter.from_mql5(response_mql5)

        if platform_response.retcode is TradeRetcode.DONE:
            updated_position = position.with_updated_sl_and_tp(sl=sl, tp=tp)
        else:
            updated_position = position

        return MarketActionResponse(platform_response=platform_response,
                                    position=updated_position)

    def close_position(self, position: Position) -> MarketActionResponse:
        builder = (ClosePositionRequestBuilder()
                   .set_symbol(position.symbol)
                   .set_volume(position.volume)
                   .set_position_ticket(position.ticket))

        if position.type == PositionType.LONG:
            builder.set_order_type(MarketOrderType.SELL)
        else:
            builder.set_order_type(MarketOrderType.BUY)

        request = builder.build()
        request_mql5 = TradeRequestAdapter.to_mql5(request)
        response_mql5 = self._platform.order_send(request_mql5)

        platform_response = PlatformResponseAdapter.from_mql5(response_mql5)

        if platform_response.retcode is TradeRetcode.DONE:
            updated_position = self.refresh_position(position)

            return MarketActionResponse(platform_response=platform_response, position=updated_position)

        return MarketActionResponse(platform_response=platform_response, position=position)

    def get_required_margin(self, order_type: MarketOrderType, symbol: Symbol, volume: float, ask: float, bid: float):
        return self._platform.order_calc_margin(order_type.value, symbol.name, volume, bid)

    def check_position_is_active(self, position: Position) -> bool:
        response = self._platform.positions_get(ticket=position.ticket)
        if response is None or len(response) == 0:
            return False
        return True

    def check_position_profit(self, position: Position) -> float:
        response = self._platform.positions_get(ticket=position.ticket)
        if response is not None and len(response) > 0:
            return response[0].profit
        
        position_deals = Mt5.history_deals_get(position=position.ticket)

        if len(position_deals) == 0:
            raise MarketServiceException(f'Position {position.ticket} does not exist in the marker, '
                                         f'neither as active nor as historical')
        
        return sum(map(lambda deal: deal.profit, position_deals))

    def compute_volume_to_match_risk(self, symbol: Symbol,
                                     risk_acc_pct: float,
                                     absolute_min_risk: float,
                                     order_type: MarketOrderType,
                                     open_price: float,
                                     sl: float) -> Optional[float]:
        ref_volume = 0.1
        account_info = self._platform.account_info()
        account_equity = account_info.equity
        account_free_margin = account_info.margin_free
        ref_risk = self._platform.order_calc_profit(order_type.get_inverse().value,
                                                    symbol.name, ref_volume, open_price, sl)

        if risk_acc_pct * account_equity / 100 < absolute_min_risk:
            risk_acc_pct = 100 * absolute_min_risk / account_equity

        ref_risk_pct = (ref_risk / account_equity) * 100
        multiplier = risk_acc_pct / ref_risk_pct

        target_volume = np.round(ref_volume * multiplier, decimals=2)

        if target_volume < 0.01:
            logger.warn('Computed target volume is less than minimum value (0.01 lots). Operation cannot be done...')
            return None

        required_margin = self._platform.order_calc_margin(order_type.value, symbol.name, target_volume, open_price)

        if account_free_margin < required_margin:
            logger.warn(f'Account free margin is not big enough to trade {target_volume} lots, reducing volume...')
            target_volume = account_free_margin * target_volume / required_margin - 0.01

            if target_volume < 0.01:
                return None

        return target_volume

    def refresh_position(self, position: Position) -> Position:
        response = self._platform.positions_get(ticket=position.ticket)
        if response is not None and len(response) > 0:
            return position.with_updated_status_and_profit(status=PositionStatus.ACTIVE, profit=response[0].profit)

        position_deals = Mt5.history_deals_get(position=position.ticket)
        
        if len(position_deals) == 0:
            raise MarketServiceException(f'Position {position.ticket} does not exist in the marker, '
                                         f'neither as active nor as historical')
        
        final_profit = sum(map(lambda deal: deal.profit, position_deals))
        return position.with_updated_status_and_profit(status=PositionStatus.CLOSE, profit=final_profit)

    def get_last_tick(self, symbol: Symbol) -> Tick:
        tick = self._platform.symbol_info_tick(symbol.name)

        return tick if tick is None else Tick(pd.Timestamp.fromtimestamp(tick.time), tick.ask, tick.bid)

    def get_equity(self):
        return self._platform.account_info().equity

    def get_free_margin(self):
        return self._platform.account_info().margin_free


class MarketServiceException(Exception):
    def __init__(self, message: str):
        self.message = message
        super(message)
