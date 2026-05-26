import time
from typing import Optional

from common.real_time_chart import RealTimeChart
from indicator.directional import DirectionalBuilder, Directional
from indicator.ema import EMA
from indicator.macdh import MACDHBuilder
from common.enumerations import (Symbol, TimeFrame, BarPriceType, Signal, MarketOrderType, PositionType,
                                 PositionStatus)
from indicator.stochastic import StochasticBuilder
from model.position import Position
from service.mock_market_service import MockMarketService
from service.order_manager import OrderManager
from trading_signal.closing_signals import StochasticInflexionCloseDetector
from trading_signal.detector import CombinedDetector
from common.logger_factory import LoggerFactory
from trading_signal.main_timeframe.stochasticlevel import DelayedStochasticMacdhInversion
from trading_signal.ref_timeframe.ema_slope import MovingAverageExpAvgSlopeDetector
from trading_signal.ref_timeframe.macd_tick import MACDHSlopeDetector
from system.safezone import SafeZoneSystem

logger = LoggerFactory.get_logger('BasicStrategy')


class BasicStrategy:
    """
    Define trading timeframe and long-term reference
    EMA slope specifies the direction of the trade.
    RSI levels will be used in the main timeframe
    """

    _current_position: Optional[Position]

    def __init__(self, symbol: Symbol, ref_tf: TimeFrame, main_tf: TimeFrame, order_manager: OrderManager):
        self._order_manager = order_manager
        self._service = order_manager.service
        self._symbol = symbol

        self._ref_tf = ref_tf
        self._main_tf = main_tf

        # Charts
        self._ref_chart = RealTimeChart(self._service, symbol, ref_tf, 80, 35, with_ongoing_bar=True)
        self._main_chart = RealTimeChart(self._service, symbol, main_tf, 200, 35, with_ongoing_bar=True)

        # Ref timeframe
        self._ref_ema = EMA(self._ref_chart, BarPriceType.CLOSE, 14)
        self._ref_macdh = (MACDHBuilder().set_chart(self._ref_chart)
                           .set_price_type(BarPriceType.CLOSE)
                           .set_signal_period(9)
                           .set_MACD_short_period(12)
                           .set_MACD_long_period(26)
                           .build())

        # Main timeframe
        # self._main_oscillator = RSI(self._main_chart, 14)
        self._main_oscillator = (StochasticBuilder()
                                 .set_chart(self._main_chart)
                                 .set_period(5)
                                 .build())

        self._main_ema = EMA(self._main_chart, BarPriceType.CLOSE, 14)
        self._main_macdh = (MACDHBuilder().set_chart(self._main_chart)
                            .set_price_type(BarPriceType.CLOSE)
                            .set_signal_period(9)
                            .set_MACD_short_period(12)
                            .set_MACD_long_period(26)
                            .build())

        # Directional indicator (used to get ATR for safezone level computation)
        self._main_directional = self._get_main_directional_indicator()

        # Safe zone to establish tp and sl
        self._safe_zone = SafeZoneSystem(self._main_ema, self._main_directional)

        # Initialize trading_signal detectors
        self._initialize_open_signal_detectors()
        self._initialize_close_signal_detectos()

        self._current_position = None
        self._update()

    def _get_main_directional_indicator(self) -> Directional:
        ref_directional_builder = DirectionalBuilder()
        ref_directional_builder.set_chart(self._main_chart)
        ref_directional_builder.set_DI_period(4)
        ref_directional_builder.set_ADX_period(4)
        ref_directional_builder.set_ATR_period(4)
        return ref_directional_builder.build()

    def _initialize_open_signal_detectors(self):
        ref_tf_inertia_detector = MovingAverageExpAvgSlopeDetector(self._ref_ema)
        ref_tf_force_detector = MACDHSlopeDetector(self._ref_macdh)

        main_tf_oscilator_force_detector = DelayedStochasticMacdhInversion(self._main_oscillator, self._main_macdh)

        self._open_signal_detector = CombinedDetector(ref_tf_inertia_detector,
                                                      ref_tf_force_detector,
                                                      main_tf_oscilator_force_detector)

    def _initialize_close_signal_detectos(self):
        self._close_signal_detector = StochasticInflexionCloseDetector(self._main_oscillator)

    def engage(self):
        while True:
            self._update()
            if self._current_position is None or self._current_position.status is PositionStatus.CLOSE:
                self.do_trade()
            else:
                if self._current_position.status is PositionStatus.CLOSE:
                    logger.warn('{}: Position {} is no longer active in the market, trying to open a new one'.format(
                        self._symbol, self._current_position.ticket))
                    continue
                self.manage_position()

            if isinstance(self._service, MockMarketService):
                self._service.advance_n_seconds(self._symbol, 1)
            else:
                time.sleep(1)

    def do_trade(self):
        """
        Analyzes the charts and indicator looking for a trade opportunity.
        If it finds one, and there isn't an open position (self._current_order.status is ACTIVE) it
        tries to open a new position.
        """
        signal_type = self.detect_opening_signal()

        if signal_type == Signal.NONE:
            logger.debug('No trading trading_signal has been found for {}'.format(self._symbol.name))
            return

        market_order_type = MarketOrderType.BUY if signal_type == Signal.BUY else MarketOrderType.SELL

        safe_zone_levels = self._safe_zone.get_possible_levels(signal_type)
        sl = safe_zone_levels.possible_stop_loss
        tp = safe_zone_levels.possible_take_profit

        if safe_zone_levels.dist_price_ptp < safe_zone_levels.dist_price_psl:
            return

        logger.info('Found {} trading_signal for {}!'.format(signal_type, self._symbol))

        order_manager_response = self._order_manager.place_market_order(self._symbol,
                                                                        market_order_type,
                                                                        volume=0.1,
                                                                        sl=sl,
                                                                        tp=tp)

        if order_manager_response.success:
            self._current_position = order_manager_response.position
            logger.info(
                'A {} position has been opened for asset {}'.format(self._current_position.type, self._symbol.name))
        else:
            logger.warn('There was a problem trying to place the order: {}'.format(order_manager_response.message))

    def manage_position(self):
        if self._current_position.status is PositionStatus.CLOSE:
            logger.error('There must be an active position in order to manage a position')
            return

        logger.debug('The {} position on {} is still active. Current profit: {}'
                     .format(self._current_position.type, self._symbol,
                             self._order_manager.check_position_profit(self._current_position)))

        if self.price_surpasses_tp() or self._close_signal_detector.should_close(self._current_position.type):
            self.close_position()
            return

    def price_surpasses_tp(self) -> bool:
        current_price = self._main_chart.get_last_bar_price(BarPriceType.CLOSE)

        if self._current_position.type == PositionType.SHORT:
            return current_price <= self._current_position.tp
        else:
            return current_price >= self._current_position.tp

    def close_position(self) -> bool:

        order_manager_response = self._order_manager.close_position(self._current_position)
        if order_manager_response.success:
            logger.info('The position on {} has been succesfully closed'.format(self._symbol))
            self._current_position = order_manager_response.position
            return True

        logger.warn('There was an error trying to close a position on {} due to {}'
                    .format(self._symbol, order_manager_response.message))
        return False

    def detect_opening_signal(self) -> Signal:
        """
        Analizes the charts/indicator to identify opening signals
        """
        return self._open_signal_detector.scan()

    def _update(self):
        self._ref_chart.update()
        self._main_chart.update()

        if self._current_position is not None:
            self._current_position = self._order_manager.refresh_position(self._current_position)
