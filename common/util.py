# mt5
import MetaTrader5 as Mt5

# AlgoTrading
from common.enumerations import MarketOrderType, Symbol


def get_required_margin(order_type: MarketOrderType, symbol: Symbol, volume: float, price: float):
    return Mt5.order_calc_margin(order_type.value, symbol.value, volume, price)

