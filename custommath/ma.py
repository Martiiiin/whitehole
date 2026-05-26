import pandas as pd
import numpy as np
from functools import reduce


def _compute_smma_step(x, y, period, res: list):
    total = (x * (period - 1) + y) / period
    res.append(total)
    return total


def compute_smma(X: pd.Series, period=14):
    # Requires an extention = period.
    # The SMA is computed in that initial period as the first SMMA for the rest of the bars
    X_init = X[:period]
    EMA_0 = np.mean(X_init)
    X_input = np.concatenate((np.array([EMA_0]), X[period:]))
    Y = []
    reduce(lambda x, y: _compute_smma_step(x, y, period, Y), X_input)
    return pd.Series(data=Y, index=X.index[period:])
