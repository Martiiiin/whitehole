import time

from common.enumerations import Symbol, TimeFrame
from common.logger_factory import LoggerFactory
from service.mock_market_service import MockMarketService
from service.order_manager import OrderManager


logger = LoggerFactory.get_logger('Strategy')


class Strategy:  # TODO All
    def __init__(self, symbol: Symbol, ref_tf: TimeFrame, main_tf: TimeFrame,
                 order_manager: OrderManager):
        self._symbol = symbol
        self._ref_tf = ref_tf
        self._main_tf = main_tf
        self._order_manager = order_manager

    def engage(self):
        while True:
            self._update_charts()
            if self._current_position is None:
                self.do_trade()
            else:
                if not self.check_position_is_active():
                    logger.warn('{}: Position {} is no longer active in the market, trying to open a new one'.format(
                        self._symbol.value, self._current_position.ticket))
                    self._current_position = None
                    continue
                self.manage_position()

            if isinstance(self._order_manager.service, MockMarketService):
                self._order_manager.service.advance_n_seconds(self._symbol, 1)
            else:
                time.sleep(0.8)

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
        self.check_update_sl()


    def _update_charts(self):
        self._ref_chart.update()
        self._main_chart.update()









