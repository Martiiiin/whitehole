from typing import Dict, Tuple

from common.enumerations import Currency, Symbol, MarketOrderType, TimeFrame, TradeRetcode, PositionType, \
    TickPriceType
from common.logger_factory import LoggerFactory
from model.position import Position
from model.tick import Tick
from model.trade_result import PlatformResponse, MarketActionResponse
from service.errors import SymbolHasNoStaticDataError
from service.historic_data_service import HistoricDataService
from service.marketservice import MarketService
from service.models.symbol_static_trading_info import SymbolStaticTradingInfo
import pandas as pd

logger = LoggerFactory.get_logger('MockMarketService')


class MockMarketService(MarketService):
    static_trading_info: Dict[Symbol, SymbolStaticTradingInfo] = {
        Symbol.AUDCAD: SymbolStaticTradingInfo(Symbol.AUDCAD, 5, int(1E5), 0.01, 2.5),
        Symbol.AUDCHF: SymbolStaticTradingInfo(Symbol.AUDCHF, 5, int(1E5), 0.01, 2.5),
        Symbol.AUDJPY: SymbolStaticTradingInfo(Symbol.AUDJPY, 5, int(1E5), 0.01, 2.5),
        Symbol.AUDUSD: SymbolStaticTradingInfo(Symbol.AUDUSD, 5, int(1E5), 0.01, 2.5),
        Symbol.CADCHF: SymbolStaticTradingInfo(Symbol.CADCHF, 3.33, int(1E5), 0.01, 2.5),
        Symbol.CADJPY: SymbolStaticTradingInfo(Symbol.CADJPY, 3.33, int(1E5), 0.01, 2.5),
        Symbol.CHFJPY: SymbolStaticTradingInfo(Symbol.CHFJPY, 3.33, int(1E5), 0.01, 2.5),
        Symbol.EURAUD: SymbolStaticTradingInfo(Symbol.EURAUD, 5, int(1E5), 0.01, 2.5),
        Symbol.EURUSD: SymbolStaticTradingInfo(Symbol.EURUSD, 3.33, int(1E5), 0.01, 2.5)
    }

    symbol_value_snapshot: Dict[Symbol, float] = {
        Symbol.AUDCAD: 0.93,
        Symbol.AUDCHF: 0.68,
        Symbol.AUDJPY: 82.21,
        Symbol.AUDUSD: 0.75,
        Symbol.CADCHF: 0.73,
        Symbol.CADJPY: 87.97,
        Symbol.CHFJPY: 120.11,
        Symbol.EURAUD: 1.58,
        Symbol.EURUSD: 1.18
    }

    @staticmethod
    def convert_to_target_currency(value: float, currency_origin: Currency, currency_target: Currency):
        """
        Converts value expressed in origin_currency to target_currency
        """
        if currency_origin == currency_target:
            return value

        for symbol, price in MockMarketService.symbol_value_snapshot.items():
            if symbol.involves_currencies(currency_origin, currency_target):
                return value * price if symbol.base == currency_origin else value / price

        raise ValueError('No snapshot provided for a symbol involving {} and {}'
                         .format(currency_origin.name, currency_target.name))

    def __init__(self, account_currency: Currency, initial_capital: int, bars_per_timeframe: Dict[TimeFrame, int]):
        """
        Provides methods to emulate the markets and perform back testing.
        account_currency -> The currency used for your simulated account.
        initial_capital -> The initial capital of your ficticious account
        """
        self._data_service = HistoricDataService(bars_per_timeframe)
        self._currency = account_currency
        self._initial_capital = initial_capital
        self._bars_per_timeframe = bars_per_timeframe
        self._free_margin = initial_capital
        self._equity = initial_capital

        self._positions: Dict[Symbol, Position] = {}
        self._next_ticket = 0

    def get_equity(self) -> float:
        return self._equity

    def get_free_margin(self) -> float:
        return self._free_margin

    @property
    def positions(self) -> Dict[Symbol, Position]:
        return self._positions

    def load_tick_data_from_file(self, symbol: Symbol, file_path: str):
        self._data_service.load_tick_data(symbol, file_path)

    def place_market_order(self, symbol: Symbol, order_type: MarketOrderType,
                           volume: float, sl: float, tp: float) -> MarketActionResponse:
        """
        Places a market order on the mock market. Returns a TradeResult.
        """
        last_tick = self.get_last_tick(symbol)
        if self._positions.get(symbol) is not None:
            return MarketActionResponse(PlatformResponse(TradeRetcode.ERROR,
                                                         comment='There is already an open position for symbol {}'
                                                         .format(symbol.name)))
        if volume < 0.01:
            return MarketActionResponse(PlatformResponse(TradeRetcode.INVALID_VOLUME,
                                                         comment='Minimum volume is 0.01 lots'))
        if (order_type == MarketOrderType.BUY and (sl > last_tick.ask or tp < last_tick.ask)
                or order_type == MarketOrderType.SELL and (sl < last_tick.bid or tp > last_tick.bid)):
            return MarketActionResponse(PlatformResponse(TradeRetcode.INVALID_STOPS, comment='SL or TP are wrong'))
        required_margin, commission = self._get_required_margin_and_commission(order_type, symbol,
                                                                               volume, last_tick.ask, last_tick.bid)
        if self._free_margin < required_margin:
            return MarketActionResponse(PlatformResponse(TradeRetcode.NO_MONEY, comment='Not enough funds'))

        position = Position(self._next_ticket, volume, symbol,
                            PositionType.LONG if order_type == MarketOrderType.BUY else PositionType.SHORT,
                            sl, tp)

        deal_price = last_tick.ask if MarketOrderType == MarketOrderType.BUY else last_tick.bid
        position.open_price = deal_price
        position.current_price = position.open_price
        position.commission = commission
        position.profit = - commission
        position.margin = required_margin - commission
        self._add_new_position(position, required_margin)
        platform_response = PlatformResponse(TradeRetcode.DONE, price=deal_price, bid=last_tick.bid, ask=last_tick.ask)
        market_action_response = MarketActionResponse(platform_response, position)
        return market_action_response

    def _get_required_margin_and_commission(self, order_type: MarketOrderType, symbol: Symbol,
                                            volume: float, ask: float, bid: float) -> Tuple[float, float]:
        """
        Returns a tuple with the required margin and the commission for the defined operation expressed
        in the account's currency.
        """
        symbol_data = MockMarketService.static_trading_info.get(symbol)
        if symbol_data is None:
            raise SymbolHasNoStaticDataError('No static data found for symbol {}'.format(symbol.name))

        req_margin_in_quoted = (symbol_data.contract_size * volume
                                * (ask if order_type == MarketOrderType.BUY else bid)
                                * symbol_data.margin)
        commision = self.convert_to_target_currency(volume * symbol_data.commision, symbol.base, self._currency)
        return (self.convert_to_target_currency(req_margin_in_quoted, symbol.quoted, self._currency) + commision,
                commision)

    def get_required_margin(self, order_type: MarketOrderType, symbol: Symbol,
                            volume: float, ask: float, bid: float) -> float:
        required_margin, _ = self._get_required_margin_and_commission(order_type, symbol, volume, ask, bid)
        return required_margin

    def get_last_bars(self, symbol: Symbol, timeframe: TimeFrame, num_bars: int) -> pd.DataFrame:
        return self._data_service.get_last_bars(symbol, timeframe, num_bars)

    def change_sl_tp(self, position: Position, sl: float, tp: float) -> PlatformResponse:
        """
        Changes stop loss (sl) and/or take profit (tp) of the specified position.
        """
        last_tick = self.get_last_tick(position.symbol)
        if (position.type == PositionType.LONG and (sl > last_tick.ask or tp < last_tick.ask)
                or position.type == PositionType.SHORT and (sl < last_tick.bid or tp > last_tick.bid)):
            return PlatformResponse(TradeRetcode.INVALID_STOPS, comment='SL or TP are not well defined')

        position.sl = sl
        position.tp = tp
        return PlatformResponse(TradeRetcode.DONE, position.ticket, position,
                                last_tick.ask if position.type == PositionType.LONG else last_tick.bid,
                                last_tick.bid, last_tick.ask, 'SL/TP changed')

    def close_position(self, position: Position) -> PlatformResponse:
        if self._positions.get(position.symbol) is None:
            return PlatformResponse(TradeRetcode.ERROR, comment='No open position found for symbol {}'
                                    .format(position.symbol.name))
        self._close_position(position)
        return PlatformResponse(TradeRetcode.DONE, position=position, comment='Position {} closed'.format(position.ticket))

    def check_position_is_active(self, position: Position) -> bool:
        return self._positions.get(position.symbol) is not None

    def check_position_profit(self, position: Position) -> float:
        """
        Compute position profit
        """
        return position.profit

    def get_last_tick(self, symbol: Symbol) -> Tick:
        return self._data_service.get_last_tick(symbol)

    def enough_founds(self, symbol: Symbol, volume: float) -> bool:
        """
        Returns true if the account has enought founds to make an operation on a specified symbol
        """
        pass

    def advance_n_seconds(self, symbol: Symbol, n: float):
        """
        Advances the market n seconds for the specified symbol.
        * Updates position current_price and profit
        * If a position on that symbol is open, it checks sl and tp and closes it if one has been hit.
        * It updates the account's equity according to the current price of the symbol.
        """
        current_ts = self._data_service.get_current_time_for_symbol(symbol)
        next_ts = current_ts + pd.Timedelta(n, 'sec')
        self._data_service.set_current_time_for_symbol(symbol, next_ts)
        position = self._positions.get(symbol)
        if position is not None:
            ticks = self._data_service.get_tick_data(symbol).loc[current_ts:next_ts]
            if position.type == PositionType.SHORT:
                ticks_trigger_sl = ticks[ticks[TickPriceType.ASK.value] >= position.sl]
                ticks_trigger_tp = ticks[ticks[TickPriceType.ASK.value] <= position.tp]
            else:
                ticks_trigger_sl = ticks[ticks[TickPriceType.BID.value] <= position.sl]
                ticks_trigger_tp = ticks[ticks[TickPriceType.BID.value] >= position.tp]

            sl_candidate = (Tick.from_single_row_dataframe(ticks_trigger_sl.iloc[[0]])
                            if len(ticks_trigger_sl) > 0 else None)
            tp_candidate = (Tick.from_single_row_dataframe(ticks_trigger_tp.iloc[[0]])
                            if len(ticks_trigger_tp) > 0 else None)

            if sl_candidate is not None or tp_candidate is not None:
                # Either Sl or Tp has been hit. Update profit and close position
                if sl_candidate is not None and tp_candidate is not None:
                    position.current_price = (sl_candidate.bid if sl_candidate.time < tp_candidate.time
                                              else tp_candidate.bid)
                elif sl_candidate is not None:
                    position.current_price = sl_candidate.bid
                elif tp_candidate is not None:
                    position.current_price = tp_candidate.bid
                position.profit = self._compute_position_profit(position)
                self.close_position(position)
                logger.info('Position on symbol {} closed at {} with profit: {}'
                            .format(symbol, position.current_price, position.profit))
            else:
                # Neither Sl nor Tp has been hit. Update profit but don't close position
                last_tick = self.get_last_tick(position.symbol)
                position.current_price = last_tick.bid
                position.profit = self._compute_position_profit(position)
                self._update_equity()

    def get_tick_data(self, symbol: Symbol):
        return self._data_service.get_tick_data(symbol)

    def _add_new_position(self, position: Position, required_margin: float):
        self._positions[position.symbol] = position
        self._next_ticket += 1
        self._free_margin -= required_margin  # Includes commission
        self._update_equity()

    def _close_position(self, position: Position):
        """
        Closes a position, updating the account's free margin and equity.
        free_margin already includes commission, so when adding a position's profit
        we ought to do it without commission, to prevent it from duplicating it.
        """
        self._free_margin += position.margin + position.profit_without_commision
        self._positions.pop(position.symbol)
        self._update_equity()
        logger.info('Position {} closed. Equity: {}'.format(position.symbol, self._equity))

    def _compute_position_profit(self, position: Position):
        if self._positions.get(position.symbol) is None:
            return 0.0

        symbol_data = MockMarketService.static_trading_info.get(position.symbol)
        distance = (position.current_price - position.open_price if position.type == PositionType.LONG
                    else position.open_price - position.current_price)
        profit_in_quoted = distance * symbol_data.contract_size * position.volume
        profit = self.convert_to_target_currency(profit_in_quoted, position.symbol.quoted, self._currency)
        return profit - position.commision

    def _update_equity(self):
        """
        Updates account's equity, by adding the free_margin (which already includes all incurred commisions)
        """
        self._equity = self._free_margin + sum((position.profit_without_commision
                                                for position in self._positions.values()))
