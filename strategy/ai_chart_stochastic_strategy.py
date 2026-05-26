import time
from typing import Optional

from common.ai_client import AILLMClient
from common.real_time_chart import RealTimeChart
from common.enumerations import (Symbol, TimeFrame, BarPriceType, Signal, MarketOrderType, PositionType,
                                 PositionStatus, EnterDetectorDecisionAction, PositionManagerDecisionAction)
from indicator.stochastic import StochasticBuilder
from model.position import Position
from service.mock_market_service import MockMarketService
from service.order_manager import OrderManager
from common.logger_factory import LoggerFactory
from trading_signal.ai_enter_detector import AIEnterDetector
from trading_signal.ai_position_manager import AIPositionManager
from trading_signal.ai_trigger import EnterDetector, PositionManager


logger = LoggerFactory.get_logger('AIChartStochasticStrategy')


class AIChartStochasticStrategy:
    _current_position: Optional[Position]
    _enter_detector: EnterDetector
    _position_manager: PositionManager

    def __init__(self, symbol: Symbol, main_tf: TimeFrame, minor_tf: TimeFrame,
                 order_manager: OrderManager, ai_client: AILLMClient):
        self._order_manager = order_manager
        self._service = order_manager.service
        self._symbol = symbol
        self._ai_client = ai_client

        self._main_tf_chart = RealTimeChart(self._service, symbol, main_tf, 100, 40, with_ongoing_bar=True)
        self._minor_tf_chart = RealTimeChart(self._service, symbol, minor_tf, 40, 40, with_ongoing_bar=True)

        self._main_tf_sch = (StochasticBuilder()
                             .set_chart(self._main_tf_chart)
                             .set_period(14)
                             .set_pctg_D_period(4)
                             .build())

        self._minor_tf_sch = (StochasticBuilder()
                              .set_chart(self._minor_tf_chart)
                              .set_period(14)
                              .set_pctg_D_period(4)
                              .build())

        self._initialize_enter_detector()
        self._initialize_position_manager()

        self._current_position = None
        self._update_chart_and_position()

    def _initialize_enter_detector(self):
        self._enter_detector = AIEnterDetector(self._main_tf_chart, self._minor_tf_chart,
                                               self._main_tf_sch, self._minor_tf_sch, self._ai_client)

    def _initialize_position_manager(self):
        self._position_manager = AIPositionManager(self._main_tf_chart, self._minor_tf_chart,
                                                   self._main_tf_sch, self._minor_tf_sch, self._ai_client)

    def _no_active_position(self):
        return self._current_position is None or self._current_position.status is PositionStatus.CLOSE

    def engage(self):
        while True:
            self._update_chart_and_position()
            if self._no_active_position():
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
                time.sleep(5 * 60)

    def do_trade(self):
        """
        Analyzes the charts and indicator looking for a trade opportunity.
        If it finds one, and there isn't an open position (self._current_order.status is ACTIVE) it
        tries to open a new position.
        """
        detector_output = self._enter_detector.scan()

        if detector_output.action == EnterDetectorDecisionAction.STAND_ASIDE:
            logger.debug('No trading trading_signal has been found for {}'.format(self._symbol.name))
            return

        if detector_output.action == EnterDetectorDecisionAction.INVALID:
            logger.debug('Invalid trading signal raised from detector for symbol {}'.format(self._symbol.name))
            return

        market_order_type = MarketOrderType.BUY if detector_output.action == EnterDetectorDecisionAction.BUY else MarketOrderType.SELL

        logger.info('Found {} trading_signal for {}!'.format(detector_output.action, self._symbol))

        last_tick = self._order_manager.get_last_tick_for_symbol(self._symbol)
        open_price = last_tick.ask if market_order_type is MarketOrderType.BUY else last_tick.bid

        volume = self._service.compute_volume_to_match_risk(self._symbol,
                                                            10, 50,
                                                            market_order_type,
                                                            open_price,
                                                            detector_output.sl)

        order_manager_response = self._order_manager.place_market_order(self._symbol,
                                                                        market_order_type,
                                                                        volume=volume,
                                                                        sl=detector_output.sl,
                                                                        tp=detector_output.tp)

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

        position_manager_decision = self._position_manager.determine_action(self._current_position)

        if position_manager_decision.action == PositionManagerDecisionAction.CLOSE:
            self.close_position()
        elif position_manager_decision.action == PositionManagerDecisionAction.CHANGE_SL:
            self._order_manager.change_open_order_sl_tp(self._current_position,
                                                        position_manager_decision.sl,
                                                        self._current_position.tp)
        elif position_manager_decision.action == PositionManagerDecisionAction.CHANGE_TP:
            self._order_manager.change_open_order_sl_tp(self._current_position,
                                                        self._current_position.sl,
                                                        position_manager_decision.tp)

    def close_position(self) -> bool:

        order_manager_response = self._order_manager.close_position(self._current_position)
        if order_manager_response.success:
            logger.info('The position on {} has been successfully closed'.format(self._symbol))
            self._current_position = order_manager_response.position
            return True

        logger.warn('There was an error trying to close a position on {} due to {}'
                    .format(self._symbol, order_manager_response.message))
        return False

    def _update_chart_and_position(self):
        self._main_tf_chart.update()
        self._minor_tf_chart.update()

        if self._current_position is not None:
            self._current_position = self._order_manager.refresh_position(self._current_position)
