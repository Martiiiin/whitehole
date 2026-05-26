from enum import Enum, auto
from functools import total_ordering


class Currency(Enum):
    EUR = 'EUR'
    USD = 'USD'
    AUD = 'AUD'
    CAD = 'CAD'
    CHF = 'CHF'
    GBP = 'GBP'
    JPY = 'JPY'
    XAU = 'XAU'
    XAG = 'XAG'
    BTC = 'BTC'


class Symbol(Enum):
    # FOREX
    EURUSD = (Currency.EUR, Currency.USD)
    AUDCAD = (Currency.AUD, Currency.CAD)
    AUDCHF = (Currency.AUD, Currency.CHF)
    AUDJPY = (Currency.AUD, Currency.JPY)
    AUDUSD = (Currency.AUD, Currency.USD)
    CADCHF = (Currency.CAD, Currency.CHF)
    CADJPY = (Currency.CAD, Currency.JPY)
    CHFJPY = (Currency.CHF, Currency.JPY)
    EURAUD = (Currency.EUR, Currency.AUD)
    EURCHF = (Currency.EUR, Currency.CHF)
    EURGBP = (Currency.EUR, Currency.GBP)
    GBPAUD = (Currency.GBP, Currency.AUD)
    GBPCHF = (Currency.GBP, Currency.CHF)
    USDJPY = (Currency.USD, Currency.JPY)
    GBPUSD = (Currency.GBP, Currency.USD)
    USDCHF = (Currency.USD, Currency.CHF)
    EURCAD = (Currency.EUR, Currency.CAD)
    # Raw materials
    XAGUSD = (Currency.XAG, Currency.USD)
    XAUUSD = (Currency.XAU, Currency.USD)
    BTCUSD = (Currency.BTC, Currency.USD)
    AAPL = (None, None)
    AMZN = (None, None)
    # Indices
    AUS200 = (None, None)
    FCHI40 = (None, None)
    GDAXI = (None, None)
    UK100 = (None, None)
    GER30 = (None, None)
    NDX100 = (None, None)
    US30 = (None, None)
    SPX500 = (None, None)
    # Stocks
    
    def __init__(self, base: Currency, quoted: Currency):
        self._base = base
        self._quoted = quoted

    @property
    def base(self):
        return self._base

    @property
    def quoted(self):
        return self._quoted

    def involves_currencies(self, a: Currency, b: Currency) -> bool:
        """
        Returns True if the symbol involves both a and b; false otherwise
        """
        return (a is not None and b is not None
                and self._base == a and self._quoted == b or self._base == b and self._quoted == a)

    @staticmethod
    def from_string(symbol_str: str):
        for symbol in Symbol:
            if symbol.name == symbol_str:
                return symbol
        raise EnumConstantParsingError(f'{symbol_str} cannot be parsed into a symbol')

    def __repr__(self):
        return self.name

    def __str__(self):
        return self.name


class EnumConstantParsingError(Exception):
    def __init__(self, message: str = 'Value cannot be parsed to an enum'):
        self.message = message
        super().__init__(message)


@total_ordering
class TimeFrame(Enum):
    M1 = 60
    M2 = 120
    M5 = 300
    M10 = 600
    M12 = 720
    M15 = 900
    M20 = 1200
    M30 = 1800
    H1 = 3600
    D1 = 86400

    @property
    def freq_str(self) -> str:
        if self == TimeFrame.M1:
            return '1min'
        if self == TimeFrame.M2:
            return '2min'
        if self == TimeFrame.M5:
            return '5min'
        if self == TimeFrame.M10:
            return '10min'
        if self == TimeFrame.M12:
            return '12min'
        if self == TimeFrame.M15:
            return '15min'
        if self == TimeFrame.M20:
            return '20min'
        if self == TimeFrame.M30:
            return '30min'
        if self == TimeFrame.H1:
            return '1hour'
        if self == TimeFrame.D1:
            return '1day'
        else:
            return ''

    def __lt__(self, other):
        if self.__class__ is other.__class__:
            return self.value < other.value
        return NotImplemented

    @staticmethod
    def from_string(value: str):
        for timeframe in TimeFrame:
            if timeframe.name == value:
                return timeframe
        raise EnumConstantParsingError(f'{value} cannot be parsed into a TimeFrame')


class BarPriceType(Enum):
    OPEN = 'open'
    HIGH = 'high'
    CLOSE = 'close'
    LOW = 'low'


class TickPriceType(Enum):
    ASK = ' ask'
    BID = ' bid'


class MarketOrderType(Enum):
    BUY = 'BUY'
    SELL = 'SELL'

    def get_inverse(self):
        if self == MarketOrderType.BUY:
            return MarketOrderType.SELL
        return MarketOrderType.BUY


class PositionType(Enum):
    SHORT = 'SHORT'
    LONG = 'LONG'

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.name

    @staticmethod
    def from_market_order_type(market_order_type: MarketOrderType):
        return PositionType.LONG if market_order_type is MarketOrderType.BUY else PositionType.SHORT


class PositionStatus(Enum):
    CLOSE = 0
    ACTIVE = 1
    
    def __str__(self):
        return self.name

    def __repr__(self):
        return self.name


class PositionNature(Enum):
    REAL = auto()
    PAPER = auto()

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.name


class LimitOrderType(Enum):
    BUY = 'BUY_LIMIT'
    SELL = 'SELL_LIMIT'


class StopOrderType(Enum):
    BUY = 'BUY_STOP'
    SELL = 'SELL_STOP'

class TradeRequestAction(Enum):
    DEAL = 'DEAL'
    PENDING = 'PENDING'
    SLTP = 'SLTP'
    MODIFY = 'MODIFY'

class OrderTimeType(Enum):
    GTC = 'GTC'
    DAY = 'MKT_DAY'
    SPECIFIED = 'MKT_SPECIFIED'
    SPECIFIED_DAY = 'MKT_SPECIFIED_DAY'

class OrderFillingType(Enum):
    FOK = 'FOK'
    IOC = 'IOC'
    RETURN = 'RETURN'

class TradeRetcode(Enum):
    DONE = 'DONE'
    ERROR = 'ERROR'
    TIMEOUT = 'TIMEOUT'
    INVALID = 'INVALID'
    INVALID_VOLUME = 'INVALID_VOLUME'
    INVALID_PRICE = 'INVALID_PRICE'
    INVALID_STOPS = 'INVALID_STOPS'
    MARKET_CLOSED = 'MARKET_CLOSED'
    NO_MONEY = 'NO_MONEY'


class OrderManagerStatus(Enum):
    BUSY = 0
    ORDER_PLACED = 1
    ORDER_FAILED = 2


class Signal(Enum):
    BUY = 0
    SELL = 1
    NONE = 2

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.name


class AverageType:
    SMA = 'SMA'
    EMA = 'EMA'


class OpenAIModels(Enum):
    GPT_3_5_TURBO = 'gpt-3.5-turbo'
    GPT_4O = 'gpt-4o'


class EnterDetectorDecisionAction(Enum):
    BUY = 'BUY'
    SELL_SHORT = 'SELL_SHORT'
    STAND_ASIDE = 'STAND_ASIDE'
    INVALID = 'INVALID'

    @staticmethod
    def parse(value: str):
        for c in EnterDetectorDecisionAction:
            if c.value == value:
                return c
        return EnterDetectorDecisionAction.INVALID


class PositionManagerDecisionAction(Enum):
    KEEP = 'KEEP'
    CLOSE = 'CLOSE'
    CHANGE_SL = 'CHANGE_SL'
    CHANGE_TP = 'CHANGE_TP'
    INVALID = 'INVALID'

    @staticmethod
    def parse(value: str):
        for c in PositionManagerDecisionAction:
            if c.value == value:
                return c
        return PositionManagerDecisionAction.INVALID


class AIClientRole(Enum):
    USER = 'user'
    SYSTEM = 'system'


class Exchange(Enum):
    """
    Major global exchanges and trading venues
    """
    # US Exchanges
    NYSE = 'NYSE'  # New York Stock Exchange
    NASDAQ = 'NASDAQ'  # NASDAQ Stock Market
    AMEX = 'AMEX'  # American Stock Exchange
    CBOE = 'CBOE'  # Chicago Board Options Exchange
    CME = 'CME'  # Chicago Mercantile Exchange
    
    # European Exchanges
    LSE = 'LSE'  # London Stock Exchange
    XETRA = 'XETRA'  # Frankfurt Stock Exchange Electronic Trading
    EURONEXT = 'EURONEXT'  # Pan-European Exchange
    SIX = 'SIX'  # Swiss Exchange
    
    # Asian Exchanges
    TSE = 'TSE'  # Tokyo Stock Exchange
    SSE = 'SSE'  # Shanghai Stock Exchange
    HKEX = 'HKEX'  # Hong Kong Stock Exchange
    SGX = 'SGX'  # Singapore Exchange
    
    # Other Major Exchanges
    TSX = 'TSX'  # Toronto Stock Exchange
    ASX = 'ASX'  # Australian Securities Exchange
    
    # Forex and Crypto
    FOREX = 'FOREX'  # Foreign Exchange Market
    CRYPTO = 'CRYPTO'  # Cryptocurrency Exchanges

    def __str__(self):
        return self.value

    def __repr__(self):
        return self.name
