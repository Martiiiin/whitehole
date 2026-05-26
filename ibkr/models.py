from dataclasses import dataclass

from common.enumerations import Symbol, Exchange


@dataclass
class IbkrSymbol:
    """
    Represents an IBKR symbol with its attributes.
    """
    symbol: Symbol
    exchange: Exchange
    conid: int
