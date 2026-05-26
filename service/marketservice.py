from abc import ABC, abstractmethod
from common.enumerations import Symbol, MarketOrderType, TimeFrame
from model.position import Position
from model.tick import Tick
from model.trade_result import MarketActionResponse
import pandas as pd


class MarketDataService(ABC):
    """Interface for retrieving market data"""
    
    @abstractmethod
    def get_last_bars(self, symbol: Symbol, timeframe: TimeFrame, num_bars: int) -> pd.DataFrame:
        """Retrieve historical price bars for a symbol"""
        pass
    
    @abstractmethod
    def get_last_tick(self, symbol: Symbol) -> Tick:
        """Get the most recent tick data for a symbol"""
        pass


class MarketPositionService(ABC):
    """Interface for position management and operations"""
    
    @abstractmethod
    def place_market_order(self, symbol: Symbol, order_type: MarketOrderType,
                          volume: float, sl: float, tp: float) -> MarketActionResponse:
        """Places a market order, returning an action response with the opened position"""
        pass
    
    @abstractmethod
    def close_position(self, position: Position) -> MarketActionResponse:
        """Closes a specified position. Returns an action response with the updated position"""
        pass
    
    @abstractmethod
    def refresh_position(self, position: Position) -> Position:
        """Refreshes a position updating its data as it's reflected by the market"""
        pass
    
    @abstractmethod
    def change_sl_tp(self, position: Position, sl: float, tp: float) -> MarketActionResponse:
        """Modify stop loss and take profit for an existing position"""
        pass
    
    @abstractmethod
    def check_position_is_active(self, position: Position) -> bool:
        """Check if a position is still active in the market"""
        pass
    
    @abstractmethod
    def check_position_profit(self, position: Position) -> float:
        """Get current profit/loss for a position"""
        pass


class MarketCalculationService(ABC):
    """Interface for market-related calculations and account information"""
    
    @abstractmethod
    def get_required_margin(self, order_type: MarketOrderType, symbol: Symbol,
                          volume: float, ask: float, bid: float) -> float:
        """Calculate required margin for a potential trade"""
        pass
    
    @abstractmethod
    def compute_volume_to_match_risk(self, symbol: Symbol,
                                   risk_acc_pct: float,
                                   absolute_min_risk: float,
                                   order_type: MarketOrderType,
                                   open_price: float,
                                   sl: float) -> float:
        """Calculate position size based on risk parameters"""
        pass
    
    @abstractmethod
    def get_equity(self) -> float:
        """Get current account equity"""
        pass
    
    @abstractmethod
    def get_free_margin(self) -> float:
        """Get available margin for new positions"""
        pass


# Composite interface for backward compatibility or convenience
class MarketService(MarketDataService, MarketPositionService, MarketCalculationService):
    """Composite interface combining all market service capabilities"""
    pass