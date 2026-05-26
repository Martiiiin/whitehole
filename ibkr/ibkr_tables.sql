-- Create table for storing IBKR symbols
CREATE TABLE IF NOT EXISTS ibkr_symbols (
    symbol TEXT NOT NULL,       -- Symbol enum value stored as text
    exchange TEXT NOT NULL,     -- Exchange where the symbol is traded
    conid INTEGER NOT NULL,     -- IBKR's contract identifier
    PRIMARY KEY (symbol, exchange)  -- A symbol is unique per exchange
);

-- Create an index on conid as it might be used for lookups
CREATE INDEX IF NOT EXISTS idx_ibkr_symbols_conid ON ibkr_symbols(conid);