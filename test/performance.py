import time
import MetaTrader5 as mt5

from chart import Chart, Symbol, TimeFrame, PriceType
from indicator.macdh import MACDHBuilder

# Connecting with MetaTrader 5
if not mt5.initialize():
    print("initialize() failed")
    mt5.shutdown()

chart = Chart(Symbol.EURUSD, TimeFrame.M5, 100, 10)
chart.update()
print(chart.data.index)

df = chart.data
ts_1 = df.index[-2]
ts_2 = df.index[-1]

def timeit(original_function):
    def wrapper():
        start = time.time()
        result = original_function()
        print(f'{original_function.__name__} took {time.time() - start} s')
        return result
    return wrapper

@timeit
def scenario_1():
    chart = Chart(Symbol.EURUSD, TimeFrame.M5, 100, 0)
    chart.update()

chart = Chart(Symbol.EURUSD, TimeFrame.M5, 100, 26 + 9)
macdh_builder = MACDHBuilder()
macdh = macdh_builder.set_chart(chart).set_MACD_long_period(26).set_MACD_short_period(12).set_price_type(PriceType.CLOSE).set_signal_period(9).build()
chart.update()

@timeit
def scenario_2():
    macdh.values

scenario_1()
scenario_2()

