import time
import numpy as np

from common.real_time_chart import RealTimeChart
from common.enumerations import Symbol, TimeFrame, BarPriceType, Signal, MarketOrderType, PositionType
from service.mock_market_service import MockMarketService
from service.order_manager import OrderManager
from indicator.ema import EMA
from indicator.macdh import MACDHBuilder
from indicator.rsi import RSI
from indicator.std import StdBands
from trading_signal.closing_signals import RsiInflexionCloseDetector
from trading_signal.detector import CombinedDetector
from trading_signal.ma import MovingAverageDetector
from trading_signal.macd import MacdDetector
from common.logger_factory import LoggerFactory
from trading_signal.main_timeframe.rsi_level import RsiLevelDetector
from indicator.directional import DirectionalBuilder
logger = LoggerFactory.get_logger('Strategy')


class ImpulseSystemStrategy:
    """
    Define trading timeframe and long-term reference
    LTR EMA slope specifies the direction of the trade.
    MACDH is used in main TF: a change of slope gives a trading_signal
    """

    def __init__(self, symbol: Symbol, ref_tf: TimeFrame, main_tf: TimeFrame, et_tf: TimeFrame,
                 order_manager: OrderManager):
        """
        LT-REF -> MACD TICK UP FROM BELLOW CENTERLINE
            INTERMEDIATE -> if ADX > adx_up -> Trade with trend, using directional
            if ADX < adx_lt-> Trade agains trend, using Stochastic
            Buy trading_signal -> Stochastic < stochastic_ut
            Sell Signal -> Stochastic > stochastic_lt
            ENTRY TECHNIQUE: Price pullback to 1 ATR from the EMA against the direction of the trade
        """
        self._order_manager = order_manager
        self._service = order_manager.service
        self._symbol = symbol

        self._ref_tf = ref_tf
        self._main_tf = main_tf
        self._et_tf = et_tf

        # Charts
        self._ref_chart = RealTimeChart(self._service, symbol, ref_tf, 80, 38, with_ongoing_bar=False)
        self._main_chart = RealTimeChart(self._service, symbol, main_tf, 200, 34, with_ongoing_bar=True)
        self._et_chart = RealTimeChart(self._service, symbol, et_tf, 80, 34, with_ongoing_bar=True)

        # Ref timeframe
        self._ref_macd = (MACDHBuilder()
                          .set_MACD_long_period(26)
                          .set_MACD_short_period(12)
                          .set_signal_period(9)
                          .set_chart(self._ref_chart)
                          .set_price_type(BarPriceType.CLOSE)
                          .build())

        # Main timeframe
        self._main_ma = EMA(self._main_chart, BarPriceType.CLOSE, 26)

        ref_directional_builder = DirectionalBuilder()
        ref_directional_builder.set_chart(self._main_chart)
        ref_directional_builder.set_DI_period(4)
        ref_directional_builder.set_ADX_period(4)
        ref_directional_builder.set_ATR_period(4)
        self._main_directional_builder = ref_directional_builder.build()

        self._et_oscillator = RSI(self._et_chart, 14)

        # StdBands for managing tp updating
        self._std_bands = StdBands(self._main_chart, BarPriceType.CLOSE)

        # Initialize trading_signal detectors
        self._initialize_open_signal_detectors()
        self._initialize_close_signal_detectors()

        self._current_position = None  # TODO put in parent class

        # main_macdh = MACDHBuilder.set_chart(main_chart)
        self._update_charts()

    def _initialize_open_signal_detectors(self):
        ref_tf_open_detector = MacdDetector(self._ref_macd)
        main_tf_open_detector = MovingAverageDetector(self._main_ma)
        et_tf_open_detector = RsiLevelDetector(self._et_oscillator, overbought_level=60, oversold_level=40)
        self._open_signal_detector = CombinedDetector(ref_tf_open_detector, main_tf_open_detector, et_tf_open_detector)

    def _initialize_close_signal_detectors(self):
        self._close_signal_detector = RsiInflexionCloseDetector(self._et_oscillator)

    def engage(self):

        while True:
            self._update_charts()
            if self._current_position is None:
                self.do_trade()
            else:
                if not self.check_position_is_active():
                    logger.warn('{}: Position {} is no longer active in the market, trying to open a new one'.format(
                        self._symbol, self._current_position.ticket))
                    self._current_position = None
                    continue
                self.manage_position()

            if isinstance(self._service, MockMarketService):
                self._service.advance_n_seconds(self._symbol, 1)
            else:
                time.sleep(0.8)

    def do_trade(self):
        """
        Analyzes the charts and indicator looking for a trade opportunity.
        If it finds one, and there isn't an open position (self._current_order -> None) it
        tries to open a new position.

        continuation: Indicates whether the trade should be a continuation (open a just-close position)
        or an opening. Continuation is based on the trend whereas opening is based on inflexion.
        """
        if self._current_position is not None:
            logger.error('There is an open order for this asset already. Skipping trading attempt')
            return

        signal_type = self.detect_opening_signal()

        if signal_type == Signal.NONE:
            logger.debug('No trading trading_signal has been found for {}'.format(self._symbol.name))
            return

        market_order_type = MarketOrderType.BUY if signal_type == Signal.BUY else MarketOrderType.SELL

        if trade_should_start(self._service, self._et_chart, signal_type):
            logger.info('Found {} trading trading_signal for {}!'.format(signal_type, self._symbol))
            sl, tp = self.compute_sl_tp(signal_type)
            order_manager_response = self._order_manager.place_market_order(self._symbol, market_order_type, 0.12, sl,
                                                                            tp)
            if order_manager_response.success:
                self._current_position = order_manager_response.position
                logger.info(
                    'A {} position has been opened for asset {} at price {}'
                    .format(self._current_position.type, self._symbol.name, self._current_position.current_price))
            else:
                logger.warn('There was a problem trying to place the order: {}'.format(order_manager_response.message))

    def manage_position(self):
        if self._current_position is None:
            logger.error('There must be an active order in order to manage a position')
            return

        if self.detect_closing_signal():
            self.close_position()
            return
        else:
            logger.debug('The {} position on {} is still active. Current profit: {}'
                         .format(self._current_position.type, self._symbol.name,
                                 self._order_manager.check_position_profit(self._current_position)))

        if self.check_price_surpasses_tp():
            self.close_reevaluate()
            return

        # Track tp and modify sl if necessary
        # self.check_update_sl()

    def check_price_surpasses_tp(self) -> bool:
        current_price = self._main_chart.get_last_bar_price(BarPriceType.CLOSE)

        if self._current_position.type == PositionType.SHORT:
            return current_price <= self._current_position.tp
        else:
            return current_price >= self._current_position.tp

    def check_update_sl(self):
        """
        Updates sl to ensure part of the profits in a favorable trade
        """
        A = 1
        atr = self._main_directional_builder.ATR.iloc[-1]
        last_price = self._main_chart.get_last_bar_price(BarPriceType.CLOSE)
        condition_long = (self._current_position.type == PositionType.LONG
                          and last_price > self._current_position.sl + atr * A)
        condition_short = (self._current_position.type == PositionType.SHORT
                           and last_price < self._current_position.sl - atr * A)

        if condition_long or condition_short:
            self.set_sl_to_distance_from_price(A)

    def set_sl_to_distance_from_price(self, atrs: float):
        """
        Sets SL to a specified distance (in ATRs) to the current price
        """
        if atrs < 0:
            logger.warn('{}: atrs must be greater than 1'.format(atrs))
            return

        last_tick = self._order_manager.get_last_tick_for_symbol(self._symbol)
        if last_tick is None:
            logger.warn('There was a problem getting the last tick for {}'.format(self._symbol))
            return

        atr = self._main_directional_builder.ATR.iloc[-1]  # last consolidated ATR
        sl_price = (last_tick.bid - atr * atrs if self._current_position.type == PositionType.LONG
                    else last_tick.ask + atr * atrs)

        # Only move sl to a more favorable position, never to increment potential losses
        condition_long = self._current_position.type == PositionType.LONG and sl_price > self._current_position.sl
        condition_short = self._current_position.type == PositionType.SHORT and sl_price < self._current_position.sl
        if not (condition_short or condition_long):
            return

        result = self._order_manager.change_open_order_sl_tp(self._current_position, sl_price,
                                                             self._current_position.tp)
        if result.success:
            self._current_position.sl = sl_price
            logger.info('{}: SL updated to {}'.format(self._symbol.name, sl_price))
            return

        logger.warn('{}: There was an error trying to update the SL'.format(self._symbol.name))

    def close_position(self) -> bool:

        order_manager_response = self._order_manager.close_position(self._current_position)
        if order_manager_response.success:
            logger.info('The position on {} has been succesfully closed'.format(self._symbol))
            self._current_position = None
            return True
        else:
            logger.warn('There was an error trying to close a position on {} due to {}'
                        .format(self._symbol, order_manager_response.message))
            return False

    def close_reevaluate(self):
        """
        Closes a position, reevaluates the market and (if favorable) opens a new one.
        """
        logger.info('{}: Closing open position and reevaluating'.format(self._symbol))
        if self.close_position():
            self.do_trade()  # just to test

    def compute_sl_tp(self, signal_type: Signal):

        if signal_type != Signal.BUY and signal_type != Signal.SELL:
            logger.error('Stop loss and take profit computation requires a trading_signal type of either BUY or SELL')
            return

        price_last_value = self._main_chart.get_last_bar_price(BarPriceType.CLOSE)
        ref_atr_last_value = self._main_directional_builder.ATR.iloc[-2]  # Consolidated value

        if signal_type == Signal.BUY:
            sl = price_last_value - 1.333 * ref_atr_last_value
            tp = price_last_value + 1.333 * ref_atr_last_value
        else:
            sl = price_last_value + 1.333 * ref_atr_last_value
            tp = price_last_value - 1.333 * ref_atr_last_value

        return sl, tp

    def detect_opening_signal(self) -> Signal:
        """
        Analizes the charts/indicator to identify opening signals
        """
        return self._open_signal_detector.scan()

    # def detect_continuation_signal(self) -> bool:
    #     """
    #     Analyzes the charts/indicator to identify continuation signals
    #     """
    #     return False

    def detect_closing_signal(self):
        if self._current_position is None:
            logger.error('There must be an active order in order to detect closing signals')
            return

        return self._close_signal_detector.should_close(self._current_position.type)

    def check_position_is_active(self):
        return self._order_manager.check_position_is_active(self._current_position)

    def check_update_tp(self):

        if self._current_position is None:
            logger.warn('In order to check update the TP of the current order, the latter must be defined')
            return
        current_tp = self._current_position.tp
        distance_to_tp = np.abs(current_tp - self._main_chart.get_last_bar_price(BarPriceType.CLOSE))
        sigma = 0.5
        std = self._std_bands.values.iloc[-1]
        if distance_to_tp < sigma * std:
            new_tp = (current_tp + sigma * std
                      if self._current_position.type == PositionType.LONG else current_tp - sigma * std)
            order_manager_response = self._order_manager.change_open_order_sl_tp(self._current_position,
                                                                                 self._current_position.sl, new_tp)
            if order_manager_response.success:
                self._current_position.tp = new_tp
                logger.info('{}: TP moved from {} to {}'.format(self._symbol, current_tp, new_tp))
            else:
                logger.warn('{}: There was a problem trying to update the tp: {}'
                            .format(self._symbol, order_manager_response.message))

    def _update_charts(self):
        self._ref_chart.update()
        self._main_chart.update()
        self._et_chart.update()
