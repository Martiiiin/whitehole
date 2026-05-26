from dotenv import load_dotenv
import os

from common.enumerations import Symbol
from ibkr.symbol_data import SqliteIbkrSymbolRepository
from ibkr.ibkr_api_service import IbkrApiService


load_dotenv()


IBKR_BASE_URL = os.getenv("IBKR_API_GATEWAY_URL")
DB_PATH = os.getenv("SQLITE_DB_PATH")


symbol_repo = SqliteIbkrSymbolRepository(DB_PATH)
ibkr_api_service = IbkrApiService(IBKR_BASE_URL, symbol_repo)

def main():
    symbol = Symbol.from_string("AAPL")  # Example symbol, can be replaced with any valid symbol
    symbols = ibkr_api_service.get_ibkr_symbols(symbol)
    print(f"IBKR symbols for {symbol}: {symbols}")

if __name__ == "__main__":
    main()