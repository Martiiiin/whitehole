import MetaTrader5 as Mt5
from .enumerations import (TimeFrame, MarketOrderType, PositionType, 
                         LimitOrderType, StopOrderType, TradeRequestAction,
                         OrderTimeType, OrderFillingType, TradeRetcode)

MT5_TIMEFRAME_TYPES = {
    TimeFrame.M1: Mt5.TIMEFRAME_M1,
    TimeFrame.M2: Mt5.TIMEFRAME_M2,
    TimeFrame.M5: Mt5.TIMEFRAME_M5,
    TimeFrame.M10: Mt5.TIMEFRAME_M10,
    TimeFrame.M12: Mt5.TIMEFRAME_M12,
    TimeFrame.M15: Mt5.TIMEFRAME_M15,
    TimeFrame.M20: Mt5.TIMEFRAME_M20,
    TimeFrame.M30: Mt5.TIMEFRAME_M30,
    TimeFrame.H1: Mt5.TIMEFRAME_H1,
    TimeFrame.D1: Mt5.TIMEFRAME_D1
}

MT5_MARKET_ORDER_TYPES = {
    MarketOrderType.BUY: Mt5.ORDER_TYPE_BUY,
    MarketOrderType.SELL: Mt5.ORDER_TYPE_SELL
}

MT5_POSITION_TYPES = {
    PositionType.LONG: Mt5.POSITION_TYPE_BUY,
    PositionType.SHORT: Mt5.POSITION_TYPE_SELL
}

MT5_LIMIT_ORDER_TYPES = {
    LimitOrderType.BUY: Mt5.ORDER_TYPE_BUY_LIMIT,
    LimitOrderType.SELL: Mt5.ORDER_TYPE_SELL_LIMIT
}

MT5_STOP_ORDER_TYPES = {
    StopOrderType.BUY: Mt5.ORDER_TYPE_BUY_STOP,
    StopOrderType.SELL: Mt5.ORDER_TYPE_SELL_STOP
}

MT5_TRADE_REQUEST_ACTIONS = {
    TradeRequestAction.DEAL: Mt5.TRADE_ACTION_DEAL,
    TradeRequestAction.PENDING: Mt5.TRADE_ACTION_PENDING,
    TradeRequestAction.SLTP: Mt5.TRADE_ACTION_SLTP,
    TradeRequestAction.MODIFY: Mt5.TRADE_ACTION_MODIFY
}

MT5_ORDER_TIME_TYPES = {
    OrderTimeType.GTC: Mt5.ORDER_TIME_GTC,
    OrderTimeType.DAY: Mt5.ORDER_TIME_DAY,
    OrderTimeType.SPECIFIED: Mt5.ORDER_TIME_SPECIFIED,
    OrderTimeType.SPECIFIED_DAY: Mt5.ORDER_TIME_SPECIFIED_DAY
}

MT5_ORDER_FILLING_TYPES = {
    OrderFillingType.FOK: Mt5.ORDER_FILLING_FOK,
    OrderFillingType.IOC: Mt5.ORDER_FILLING_IOC,
    OrderFillingType.RETURN: Mt5.ORDER_FILLING_RETURN
}

MT5_TRADE_RETCODES = {
    TradeRetcode.DONE: Mt5.TRADE_RETCODE_DONE,
    TradeRetcode.ERROR: Mt5.TRADE_RETCODE_ERROR,
    TradeRetcode.TIMEOUT: Mt5.TRADE_RETCODE_TIMEOUT,
    TradeRetcode.INVALID: Mt5.TRADE_RETCODE_INVALID,
    TradeRetcode.INVALID_VOLUME: Mt5.TRADE_RETCODE_INVALID_VOLUME,
    TradeRetcode.INVALID_PRICE: Mt5.TRADE_RETCODE_INVALID_PRICE,
    TradeRetcode.INVALID_STOPS: Mt5.TRADE_RETCODE_INVALID_STOPS,
    TradeRetcode.MARKET_CLOSED: Mt5.TRADE_RETCODE_MARKET_CLOSED,
    TradeRetcode.NO_MONEY: Mt5.TRADE_RETCODE_NO_MONEY
}
