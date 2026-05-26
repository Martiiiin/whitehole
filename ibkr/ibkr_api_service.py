from typing import List, Dict, Any, Union
import urllib.parse
import requests
import urllib3, urllib
from datetime import datetime
import pandas as pd
from pandas import DataFrame

from common.enumerations import Symbol, Exchange, TimeFrame, BarPriceType
from ibkr.enumerations import BarType, IbkrHistoricalPeriod
from ibkr.ibkr_mappings import IBKR_TIMEFRAME_TYPES
from ibkr.models import IbkrSymbol
from ibkr.symbol_data import IbkrSymbolRepository


urllib3.disable_warnings()


STOCK_SYMBOLS = "/trsrv/stocks"
OHLCV_HISTORY = "/hmds/history"


class IbkrApiService:
    def __init__(self, base_url: str, symbol_repo: IbkrSymbolRepository):
        self.base_url = base_url
        self.symbol_repo = symbol_repo

    def get_ibkr_symbols(self, symbol: Symbol) -> List[IbkrSymbol]:
        # First check repository for cached symbols
        cached_data = self.symbol_repo.get_by_symbol(symbol)
        if cached_data:
            return cached_data
            
        # Fetch from IBKR API if not cached
        response = requests.get(f"{self.base_url}{STOCK_SYMBOLS}?symbols={symbol.name}", verify=False)
        response.raise_for_status()
        
        api_data = response.json()
        
        result = []
        if symbol.name in api_data:
            new_symbols = self._convert_api_data_to_ibkr_symbols(symbol, api_data[symbol.name])
            for ibkr_symbol in new_symbols:
                self.symbol_repo.put(ibkr_symbol)
            return new_symbols
                
        return result
    
    def get_historical_data(self, symbol: IbkrSymbol, 
                            bar: TimeFrame, from_ts: datetime, 
                            period: IbkrHistoricalPeriod, bar_type: BarType, 
                            outside_rth: bool = False) -> DataFrame:
        params = {
            "conid": symbol.conid,
            "period": period.value,
            "bar": IBKR_TIMEFRAME_TYPES[bar],
            "outsideRth": outside_rth,
            "barType": bar_type.value,
            "startTime": from_ts.strftime("%Y%m%d-%H:%M:%S"),
            "direction": -1
        }
        
        response = requests.get(f"{self.base_url}{OHLCV_HISTORY}", params=params, verify=False)
        response.raise_for_status()
        
        data = response.json()
        if "data" not in data:
            return DataFrame()
            
        df = DataFrame(data["data"])
        if len(df) == 0:
            return df
            
        df.loc[:, 'time'] = pd.to_datetime(df['t'], unit='ms')
        df = df.drop('t', axis=1)
        
        # Rename columns to match internal format
        df = df.rename(columns={
            'o': BarPriceType.OPEN.value,
            'h': BarPriceType.HIGH.value,
            'l': BarPriceType.LOW.value,
            'c': BarPriceType.CLOSE.value,
            'v': 'volume'
        })
        
        # Set time as index
        df = df.set_index('time')
        return df
    
    def _convert_api_data_to_ibkr_symbols(self, symbol: Symbol, api_data: List[Dict[str, Any]]) -> List[IbkrSymbol]:
        """Convert IBKR API response data to IbkrSymbol objects"""
        result = []
        for contract_data in api_data:
            # Each symbol can have multiple contracts across different exchanges
            for contract in contract_data.get("contracts", []):
                try:
                    exchange = Exchange[contract["exchange"]]
                    result.append(IbkrSymbol(
                        symbol=symbol,
                        exchange=exchange,
                        conid=contract["conid"]
                    ))
                except KeyError:
                    # Skip if required fields are missing or exchange is not in our enum
                    continue
        return result

