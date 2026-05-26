from typing import Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common.enumerations import Symbol, Currency, TimeFrame, MarketOrderType, BarPriceType
from common.account_info import AccountInfo
from common.real_time_chart import RealTimeChart
from figures.extremes import ExtremeLevelsDetector
from indicator.rsi import RSI
from indicator.smma import SMMA
from service.mock_market_service import MockMarketService
from service.order_manager import OrderManager
from strategy.impulse_system import ImpulseSystemStrategy

numbars_per_timeframe = {
    TimeFrame.M30: 50,
    TimeFrame.M5: 100,
    TimeFrame.M1: 200
}
market_service = MockMarketService(Currency.EUR, 2000, numbars_per_timeframe)
market_service.load_tick_data_from_file(Symbol.EURAUD,
                                        'C:/Projects/XAlgoTrading/whitehole/resources/EURCAD_mt5_ticks.csv')
order_manager = OrderManager(market_service)
strategy = ImpulseSystemStrategy(Symbol.EURAUD, TimeFrame.M30, TimeFrame.M5, TimeFrame.M1, order_manager)
strategy.engage()

