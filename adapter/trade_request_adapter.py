from enum import Enum
from model.trade_request import TradeRequest


class Mql5TradeRequestProperty(Enum):
    ACTION = 'action'
    ORDER = 'order'
    SYMBOL = 'symbol'
    VOLUME = 'volume'
    PRICE = 'price'
    SL = 'sl'
    TP = 'tp'
    TYPE = 'type'
    TYPE_FILLING = 'type_filling'
    TYPE_TIME = 'type_time'
    EXPIRATION = 'expiration'
    POSITION = 'position'
    COMMENT = 'comment'


class TradeRequestAdapter:

    @staticmethod
    def to_mql5(request: TradeRequest) -> dict:
        mql5_request = {
            Mql5TradeRequestProperty.ACTION.value: request.action.value
        }

        if request.order_ticket is not None:
            mql5_request[Mql5TradeRequestProperty.ORDER.value] = request.order_ticket
        
        if request.symbol is not None:
            mql5_request[Mql5TradeRequestProperty.SYMBOL.value] = request.symbol.name
        
        if request.volume is not None:
            mql5_request[Mql5TradeRequestProperty.VOLUME.value] = request.volume
        
        if request.price is not None:
            mql5_request[Mql5TradeRequestProperty.PRICE.value] = request.price
        
        if request.sl is not None:
            mql5_request[Mql5TradeRequestProperty.SL.value] = request.sl
        
        if request.tp is not None:
            mql5_request[Mql5TradeRequestProperty.TP.value] = request.tp
        
        if request.order_type is not None:
            mql5_request[Mql5TradeRequestProperty.TYPE.value] = request.order_type.value
        
        if request.filling_type is not None:
            mql5_request[Mql5TradeRequestProperty.TYPE_FILLING.value] = request.filling_type.value
        
        if request.time_type is not None:
            mql5_request[Mql5TradeRequestProperty.TYPE_TIME.value] = request.time_type.value
        
        if request.expiration is not None:
            mql5_request[Mql5TradeRequestProperty.EXPIRATION.value] = request.expiration

        if request.position_ticket is not None:
            mql5_request[Mql5TradeRequestProperty.POSITION.value] = request.position_ticket
        
        if request.comment is not None:
            mql5_request[Mql5TradeRequestProperty.COMMENT.value] = request.comment

        return mql5_request
