from common.enumerations import Symbol, MarketOrderType, TradeRequestAction, OrderTimeType, OrderFillingType
from common.logger_factory import LoggerFactory

logger = LoggerFactory.get_logger('TradeRequest')


class TradeRequest:

    def __init__(self, action: TradeRequestAction):
        self.action = action
        self.order_ticket = None
        self.symbol = None
        self.volume = None
        self.price = None
        self.sl = None
        self.tp = None
        self.order_type = None
        self.filling_type = None
        self.time_type = None
        self.expiration = None
        self.position_ticket = None
        self.comment = None    


class PlaceMarketOrderBuilder:

    def __init__(self):
        self._symbol = None
        self._order_type = None
        self._volume = None
        self._sl = None
        self._tp = None

    def set_symbol(self, symbol: Symbol):
        self._symbol = symbol
        return self

    def set_order_type(self, order_type: MarketOrderType):
        self._order_type = order_type
        return self

    def set_volume(self, volume: float):
        self._volume = volume
        return self

    def set_sl(self, sl: float):
        self._sl = sl
        return self

    def set_tp(self, tp: float):
        self._tp = tp
        return self

    def build(self):
        if self._symbol is None:
            logger.error('"symbol" property must be set when building a PlaceMarketOrder')
            return None
        if self._order_type is None:
            logger.error('"_order_type" property must be set when building a PlaceMarketOrder')
            return None
        if self._volume is None:
            logger.error('"volume" property must be set when building a PlaceMarketOrder')
            return None
        if self._sl is None:
            logger.error('"sl" property must be set when building a PlaceMarketOrder')
            return None
        if self._tp is None:
            logger.error('"tp" property must be set when building a PlaceMarketOrder')
            return None
        return PlaceMarketOrder(self)

    @property
    def symbol(self):
        return self._symbol

    @property
    def volume(self):
        return self._volume

    @property
    def sl(self):
        return self._sl

    @property
    def tp(self):
        return self._tp

    @property
    def order_type(self):
        return self._order_type


class PlaceMarketOrder(TradeRequest):
    
    def __init__(self, builder: PlaceMarketOrderBuilder):
        super().__init__(TradeRequestAction.DEAL)
        self.symbol = builder.symbol
        self.volume = builder.volume
        self.sl = builder.sl
        self.tp = builder.tp
        self.order_type = builder.order_type
        self.time_type = OrderTimeType.GTC
        self.filling_type = OrderFillingType.FOK


class ChangeSlTpBuilder:

    def __init__(self):
        self._position_ticket = None
        self._symbol = None
        self._sl = None
        self._tp = None

    def set_position_ticket(self, position_ticket):
        self._position_ticket = position_ticket
        return self

    def set_symbol(self, symbol):
        self._symbol = symbol
        return self

    def set_sl(self, sl: float):
        self._sl = sl
        return self

    def set_tp(self, tp: float):
        self._tp = tp
        return self

    def build(self):
        if self._position_ticket is None:
            logger.error('"position_ticket" property must be set when building a ChangeSlTpRequest')
            return None
        if self._symbol is None:
            logger.error('"symbol" property must be set when building a ChangeSlTpRequest')
            return None
        if self._sl is None:
            logger.error('"sl" property must be set when building a ChangeSlTpRequest')
            return None
        if self._tp is None:
            logger.error('"tp" property must be set when building a ChangeSlTpRequest')
            return None
        return ChangeSlTp(self)

    @property
    def position_ticket(self):
        return self._position_ticket

    @property
    def sl(self):
        return self._sl

    @property
    def tp(self):
        return self._tp

    @property
    def symbol(self):
        return self._symbol


class ChangeSlTp(TradeRequest):
    def __init__(self, builder):
        super().__init__(TradeRequestAction.SLTP)
        self.position_ticket = builder.position_ticket
        self.sl = builder.sl
        self.tp = builder.tp
        self.symbol = builder.symbol


class ClosePositionRequestBuilder:
    def __init__(self):
        self._position_ticket = None
        self._symbol = None
        self._volume = None
        self._order_type = None

    def set_position_ticket(self, position_ticket):
        self._position_ticket = position_ticket
        return self

    def set_symbol(self, symbol):
        self._symbol = symbol
        return self

    def set_volume(self, volume):
        self._volume = volume
        return self

    def set_order_type(self, order_type: MarketOrderType):
        self._order_type = order_type
        return self

    def build(self):
        if self._position_ticket is None:
            logger.error('"position_ticket" property must be set when building a ClosePositionRequest')
            return None
        if self._symbol is None:
            logger.error('"symbol" property must be set when building a ClosePositionRequest')
            return None
        if self._volume is None:
            logger.error('"volume" property must be set when building a ClosePositionRequest')
            return None
        if self._order_type is None:
            logger.error('"order_type" property must be set when building a ClosePositionRequest')
            return None
        return ClosePositionRequest(self)

    @property
    def symbol(self):
        return self._symbol

    @property
    def position_ticket(self):
        return self._position_ticket

    @property
    def volume(self):
        return self._volume

    @property
    def order_type(self):
        return self._order_type


class ClosePositionRequest(TradeRequest):
    def __init__(self, builder: ClosePositionRequestBuilder):
        super().__init__(TradeRequestAction.DEAL)
        self.symbol = builder.symbol
        self.position_ticket = builder.position_ticket
        self.volume = builder.volume
        self.order_type = builder.order_type
