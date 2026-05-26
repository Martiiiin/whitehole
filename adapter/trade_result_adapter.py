from model.trade_result import PlatformResponse
from common.enumerations import TradeRetcode


class PlatformResponseAdapter:

    @staticmethod
    def from_mql5(mql5_response) -> PlatformResponse:
        trade_retcode = PlatformResponseAdapter.adapt_retcode(mql5_response.retcode)
        trade_result = PlatformResponse(trade_retcode,
                                        mql5_response.order,
                                        price=mql5_response.price,
                                        bid=mql5_response.bid,
                                        ask=mql5_response.ask,
                                        comment=mql5_response.comment)
        return trade_result

    @staticmethod
    def adapt_retcode(retcode: int) -> TradeRetcode:
        from common.enumerations import MT5_TRADE_RETCODES
        
        # Reverse lookup: find the enum key based on the MT5 value
        for enum_key, mt5_value in MT5_TRADE_RETCODES.items():
            if mt5_value == retcode:
                return enum_key
                
        # Default fallback
        return TradeRetcode.ERROR
