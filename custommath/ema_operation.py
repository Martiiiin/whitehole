from functools import reduce

import pandas as pd
import numpy as np


def _compute_ema_step(x, y, a, res: list):
    total = x * (1 - a) + y * a
    res.append(total)
    return total


def compute_ema(X: pd.Series, period=14):
    # Requires an extention = period.
    # The SMA is computed in that initial period as the first EMA for the rest of the bars
    sf = 2 # Smoothing factor
    X_init = X[:period]
    ema_0 = np.mean(X_init)
    a = sf / (1 + period)
    H = np.array([1 - a, a])
    X_input = np.concatenate((np.array([ema_0]), X[period:]))
    Y = []
    reduce(lambda x, y: _compute_ema_step(x, y, a, Y), X_input)
    return pd.Series(data=Y, index=X.index[period:])
