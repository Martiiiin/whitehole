import numpy as np
import pandas as pd

from common.enumerations import Currency, Symbol, TimeFrame, BarPriceType
from common.real_time_chart import RealTimeChart
from service.mock_market_service import MockMarketService

# Statistics on the bar after a transition

market_service = MockMarketService(Currency.EUR, 2000)
market_service.load_tick_data_from_file(Symbol.EURUSD,
                                        'C:/Projects/XAlgoTrading/whitehole/resources/EURUSD_mt5_ticks.csv')
chart = RealTimeChart(market_service, Symbol.EURUSD, TimeFrame.M1, 10000, 2, False)
chart.update()

PP = 0
NN = 0
rest = 0  # PNP and NPN


def get_bar_sign(bar):
    return 1 if bar[BarPriceType.CLOSE.value] - bar[BarPriceType.OPEN.value] > 0 else -1


for i in range(len(chart.data) - 1):
    bar_a = chart.data.iloc[i]
    bar_b = chart.data.iloc[i + 1]
    sign_a = get_bar_sign(bar_a)
    sign_b = get_bar_sign(bar_b)
    if sign_a == 1:
        if sign_b == 1:
            PP += 1
        else:
            rest += 1


total = PP + NN + rest
nn_pctg = NN / total * 100
pp_pctg = PP / total * 100
rest_pctg = rest / total * 100

print('nn: {}%'.format(nn_pctg))
print('pp: {}%'.format(pp_pctg))
print('rest: {}%'.format(rest_pctg))

print(NN)
print(PP)
print(rest)




