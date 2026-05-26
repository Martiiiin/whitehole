from datetime import datetime
from ibkr.enumerations import BarType, IbkrHistoricalPeriod
from common.enumerations import Symbol, TimeFrame
from ibkr.ibkr_api_service import IbkrApiService
from model.tick import Tick
from service.marketservice import MarketDataService
import pandas as pd


class IbkrMarketDataService(MarketDataService):

    _api_service: IbkrApiService

    def __init__(self, api_service: IbkrApiService):
        self._api_service = api_service

    def get_last_bars(self, symbol: Symbol, timeframe: TimeFrame, num_bars: int) -> pd.DataFrame:
        """Retrieve historical price bars for a symbol"""
        ibkr_symbols = self._api_service.get_ibkr_symbols(symbol)

        if not ibkr_symbols:
            raise ValueError(f"No IBKR symbol found for {symbol}")
            
        ibkr_symbol = ibkr_symbols[0]
        
        df = self._get_historical_data_recursive(
            ibkr_symbol=ibkr_symbol,
            timeframe=timeframe,
            num_bars=num_bars
        )
        
        if df.empty:
            return df
            
        return df.tail(num_bars)
    
    def get_last_tick(self, symbol: Symbol) -> Tick:
        """Get the most recent tick data for a symbol"""
        pass
    
    def _get_historical_data_recursive(self, ibkr_symbol: str, timeframe: TimeFrame, 
                                       num_bars: int, end_ts: datetime = None, attempts: int = 3) -> pd.DataFrame:

        if attempts <= 0:
            return pd.DataFrame()
            
        end_ts = end_ts or datetime.now()
        period = self._select_period(timeframe, num_bars)
        
        df = self._api_service.get_historical_data(
            symbol=ibkr_symbol,
            bar=timeframe,
            from_ts=end_ts,
            period=period,
            bar_type=BarType.MIDPOINT,
            outside_rth=True
        )
        
        if df.empty:
            return df
            
        if len(df) < num_bars and attempts > 1:
            remaining_bars = num_bars - len(df)
            
            earliest_ts = df.index.min()
            
            earlier_df = self._get_historical_data_recursive(
                ibkr_symbol=ibkr_symbol,
                timeframe=timeframe,
                num_bars=remaining_bars,
                end_ts=earliest_ts,
                attempts=attempts - 1
            )
            
            if not earlier_df.empty:
                df = pd.concat([earlier_df, df])
                
        return df
    
    def _select_period(self, timeframe: TimeFrame, num_bars: int) -> IbkrHistoricalPeriod:
        """Select an appropriate IBKR period that will cover the requested number of bars"""
        seconds = timeframe.value * num_bars
        minutes = seconds / 60
        days = minutes / (24 * 60)
        
        if days <= 1:
            return IbkrHistoricalPeriod.DAY_1
        elif days <= 2:
            return IbkrHistoricalPeriod.DAY_2
        elif days <= 3:
            return IbkrHistoricalPeriod.DAY_3
        elif days <= 5:
            return IbkrHistoricalPeriod.DAY_5
        elif days <= 7:
            return IbkrHistoricalPeriod.DAY_7
        elif days <= 10:
            return IbkrHistoricalPeriod.DAY_10
        elif days <= 15:
            return IbkrHistoricalPeriod.DAY_15
        elif days <= 30:
            return IbkrHistoricalPeriod.DAY_30
        else:
            months = days / 30
            if months <= 1:
                return IbkrHistoricalPeriod.MONTH_1
            elif months <= 2:
                return IbkrHistoricalPeriod.MONTH_2
            elif months <= 3:
                return IbkrHistoricalPeriod.MONTH_3
            elif months <= 6:
                return IbkrHistoricalPeriod.MONTH_6
            else:
                return IbkrHistoricalPeriod.YEAR_1