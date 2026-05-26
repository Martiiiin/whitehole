import argparse
import threading

from common.enumerations import Symbol, TimeFrame, MarketOrderType
from exceptions import ParamsFilePathNotProvided, ParamNotFound
from params import Params, ParamLabel
from service.mt5_service import Mt5Service
from service.order_manager import OrderManager
from strategy.pinbar_strategy import PinBarStrategy


def main():
    parser = argparse.ArgumentParser(description='Trading bot for MetaTrader 5. Built by Martin Prieto Aguilera')

    # Define the expected arguments
    parser.add_argument('-p', type=str, help='Absolute path to the params json file')

    # Parse the arguments
    args = parser.parse_args()

    # Access the parsed arguments
    print(f'Parameters path: {args.p}')

    if args.p is None:
        raise ParamsFilePathNotProvided()

    params = Params(args.p)

    print(f'Parameters loaded: {params}')

    timeframe_str = params.get_param_else_error(ParamLabel.TIMEFRAME, ParamNotFound(ParamLabel.TIMEFRAME))
    timeframe = TimeFrame.from_string(timeframe_str)

    symbols = []
    for symbol_str in params.get_param_else_error(ParamLabel.SYMBOLS, ParamNotFound(ParamLabel.SYMBOLS)):
        symbols.append(Symbol.from_string(symbol_str))

    market_service = Mt5Service()
    order_manager = OrderManager(market_service)

    print('Initialization completed successfully!')
    print('Looking for viable trades...')

    threads = []

    def execute_strategy_on_asset(s):
        strategy = PinBarStrategy(s, timeframe, order_manager=order_manager, params=params)
        strategy.engage()

    for symbol in symbols:
        thread_for_strategy = threading.Thread(target=execute_strategy_on_asset, args=[symbol])
        thread_for_strategy.daemon = True
        thread_for_strategy.start()
        threads.append(thread_for_strategy)

    for thread in threads:
        thread.join()


if __name__ == '__main__':
    main()

