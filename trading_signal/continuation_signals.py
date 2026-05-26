import numpy as np
from indicator.ema import EMA
from common.enumerations import Signal


def ref_avgemaslope_main_avgemaslope(ref_ema: EMA, main_ema: EMA) -> Signal:
    """
    Analizes the charts/indicator to identify trading signals
    True -> A trading_signal has been detected
    False -> No trading_signal
    """
    # Compute ema derivative average and compare the last dema value with avg
    window = 2
    ref_ema_values = ref_ema.values

    ref_ema_derivative = np.diff(ref_ema_values)
    idx_ema_derivative_positive = ref_ema_derivative > 0
    idx_ema_derivative_negative = ref_ema_derivative < 0

    ref_ema_positive_derivative_avg = (np.mean(ref_ema_derivative[idx_ema_derivative_positive])
                                       if len(idx_ema_derivative_positive) > 0 else 0.0)
    ref_ema_negative_derivative_avg = (np.mean(ref_ema_derivative[idx_ema_derivative_negative])
                                       if len(idx_ema_derivative_negative) > 0 else 0.0)

    ref_ema_win_derivative_avg = np.mean(ref_ema_derivative[-window+1:])
    # If slope > 0, give trading_signal when main_macdh changes slope from negative to positive
    # If slope < 0, give trading_signal when main_macdh changes slope from positive to negative
    main_ema_derivative = np.diff(main_ema.values.iloc[-3:])
    main_ema_2nd_derivative = np.diff(main_ema_derivative)[0]
    main_ema_derivative_avg = np.mean(main_ema_derivative)

    if (ref_ema_negative_derivative_avg > ref_ema_win_derivative_avg >= ref_ema_derivative[-1]
            and main_ema_derivative_avg < 0 and main_ema_2nd_derivative <= 0):
        return Signal.SELL

    if (ref_ema_positive_derivative_avg < ref_ema_win_derivative_avg <= ref_ema_derivative[-1]
            and main_ema_derivative_avg > 0 and main_ema_2nd_derivative >= 0):
        return Signal.BUY

    return Signal.NONE
