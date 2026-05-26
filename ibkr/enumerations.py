from enum import Enum


class BarType(Enum):
    LAST = 'Last',
    BID = 'Bid',
    ASK = 'Ask',
    MIDPOINT = 'Midpoint',
    FEE_RATE = 'FeeRate',
    INVENTORY = 'Inventory'


class IbkrHistoricalPeriod(Enum):
    # Days
    DAY_1 = "1d"
    DAY_2 = "2d" 
    DAY_3 = "3d"
    DAY_5 = "5d"
    DAY_7 = "7d"
    DAY_10 = "10d"
    DAY_15 = "15d"
    DAY_30 = "30d"

    # Weeks
    WEEK_1 = "1w"
    WEEK_2 = "2w"
    WEEK_4 = "4w"

    # Months
    MONTH_1 = "1m"
    MONTH_2 = "2m"
    MONTH_3 = "3m"
    MONTH_6 = "6m"
    
    # Years
    YEAR_1 = "1y"
    YEAR_2 = "2y"
    YEAR_5 = "5y"



