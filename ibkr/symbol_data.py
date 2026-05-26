from abc import ABC, abstractmethod
from typing import List, Optional
import sqlite3

from common.enumerations import Exchange, Symbol
from ibkr.models import IbkrSymbol

class IbkrSymbolRepository(ABC):

    @abstractmethod
    def get(self, symbol: Symbol, exchange: Exchange) -> Optional[IbkrSymbol]:
        pass

    @abstractmethod
    def get_by_symbol(self, symbol: Symbol) -> List[IbkrSymbol]:
        pass

    @abstractmethod
    def put(self, symbol: IbkrSymbol):
        pass


class SqliteIbkrSymbolRepository(IbkrSymbolRepository):
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._ensure_table_exists()

    def _ensure_table_exists(self):
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS ibkr_symbols (
                    symbol TEXT NOT NULL,
                    exchange TEXT NOT NULL,
                    conid INTEGER NOT NULL,
                    PRIMARY KEY (symbol, exchange)
                )
            """)
            conn.commit()

    def get(self, symbol: Symbol, exchange: Exchange) -> Optional[IbkrSymbol]:
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT conid FROM ibkr_symbols WHERE symbol = ? AND exchange = ?",
                (symbol.name, exchange.name)
            )
            result = cur.fetchone()
            if result is None:
                return None
            
            return IbkrSymbol(
                symbol=symbol,
                exchange=exchange,
                conid=result[0]
            )

    def get_by_symbol(self, symbol: Symbol) -> List[IbkrSymbol]:
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT exchange, conid FROM ibkr_symbols WHERE symbol = ?",
                (symbol.name,)
            )
            results = cur.fetchall()
            return [
                IbkrSymbol(
                    symbol=symbol,
                    exchange=Exchange[exchange],
                    conid=conid
                )
                for exchange, conid in results
            ]

    def put(self, symbol: IbkrSymbol):
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO ibkr_symbols (symbol, exchange, conid)
                VALUES (?, ?, ?)
                ON CONFLICT(symbol, exchange) 
                DO UPDATE SET conid = excluded.conid
                """,
                (symbol.symbol.name, symbol.exchange.name, symbol.conid)
            )
            conn.commit()

