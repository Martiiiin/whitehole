import pandas as pd
import numpy as np


def compute_derivative(X: pd.Series):
    # Requires an extention of 1.
    # The SMA for the first bar si computed using the extended data and the first bar
    return pd.Series(np.diff(X), index=X.index[1:])
