import pandas as pd


def compute_SMA(X: pd.Series, period=13):
    # Requires an extention = period - 1.
    # The SMA for the first bar is computed using the extended data and the first bar
    return X.rolling(period).mean()[period-1:]
