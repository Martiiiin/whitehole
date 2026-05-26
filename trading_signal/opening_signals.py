import numpy as np
from indicator.ema import EMA
from indicator.macdh import MACDH
from common.enumerations import Signal


def ref_emaslope_main_changemacdhslope(ref_ema: EMA, main_macdh: MACDH) -> Signal:
    """
    Analizes the charts/indicator to identify trading signals
    True -> A trading_signal has been detected
    False -> No trading_signal
    """
    # Analyze _ref_ema slope
    ref_ema_values = ref_ema.values[-2:]
    ref_ema_slope = np.diff(ref_ema_values)[0]
    # If slope > 0, give trading_signal when main_macdh changes slope from negative to positive
    # If slope < 0, give trading_signal when main_macdh changes slope from positive to negative
    main_macdh_values = main_macdh.values[-3:]
    main_macdh_slope = np.diff(main_macdh_values)
    if ref_ema_slope < 0 and main_macdh_slope[-2] > 0 and main_macdh_slope[-1] < 0:
        return Signal.SELL
    
    if ref_ema_slope > 0 and main_macdh_slope[-2] < 0 and main_macdh_slope[-1] > 0:
        return Signal.BUY

    return Signal.NONE


def ref_ema2ndslopeslope_main_changemacdhslope(ref_ema: EMA, main_macdh: MACDH) -> Signal:
    """
    Analizes the charts/indicator to identify trading signals
    True -> A trading_signal has been detected
    False -> No trading_signal
    """
    # Analyze _ref_ema derivative and second derivative
    ref_ema_values = ref_ema.values[-3:]
    ref_ema_derivative = np.diff(ref_ema_values)
    ref_ema_2nd_derivative = np.diff(ref_ema_derivative)[0]
    # If slope > 0, give trading_signal when main_macdh changes slope from negative to positive
    # If slope < 0, give trading_signal when main_macdh changes slope from positive to negative
    main_macdh_values = main_macdh.values[-3:]
    main_macdh_slope = np.diff(main_macdh_values)
    if (ref_ema_derivative[-1] < 0 and ref_ema_2nd_derivative < 0
            and main_macdh_slope[-2] > 0 and main_macdh_slope[-1] < 0):
        return Signal.SELL
    
    if (ref_ema_derivative[-1] > 0 and ref_ema_2nd_derivative > 0
            and main_macdh_slope[-2] < 0 and main_macdh_slope[-1] > 0):
        return Signal.BUY

    return Signal.NONE


def ref_avgemaslope_main_inflexion(ref_ema: EMA, main_ema: EMA):

    # REF
    window = 10
    ref_ema_values = ref_ema.values.iloc[-window + 1:]
    ref_ema_derivative = np.diff(ref_ema_values)
    ref_ema_derivative_avg = np.mean(ref_ema_derivative)

    # MAIN
    main_ema_values = main_ema.values
    main_ema_derivative = np.diff(main_ema_values)
    main_ema_2nd_derivative = np.diff(main_ema_derivative)

    indx_2nd_derivative_positive = main_ema_2nd_derivative > 0
    indx_2nd_derivative_negative = main_ema_2nd_derivative < 0
    main_ema_positive_2nd_derivative_avg = (np.mean(main_ema_2nd_derivative[indx_2nd_derivative_positive])
                                            if len(indx_2nd_derivative_positive) > 0 else 0.0)
    main_ema_negative_2nd_derivative_avg = (np.mean(main_ema_2nd_derivative[indx_2nd_derivative_negative])
                                            if len(indx_2nd_derivative_negative) > 0 else 0.0)

    if (0 > ref_ema_derivative_avg > ref_ema_derivative[-1]
            and main_ema_2nd_derivative[-1] < main_ema_negative_2nd_derivative_avg
            and main_ema_derivative[-1] >= 0):
        return Signal.SELL
    
    if (0 < ref_ema_derivative_avg < ref_ema_derivative[-1]
            and main_ema_2nd_derivative[-1] > main_ema_positive_2nd_derivative_avg
            and main_ema_derivative[-1] <= 0):
        return Signal.BUY
    
    return Signal.NONE


def ref_avgslope_main_slopeafterdoubleinflx(ref_ema: EMA, main_ema: EMA):
    # REF
    window = 10
    ref_ema_values = ref_ema.values.iloc[-window + 1:]
    ref_ema_derivative = np.diff(ref_ema_values)
    ref_ema_derivative_avg = np.mean(ref_ema_derivative)

    # MAIN
    main_ema_values = main_ema.values.iloc[-4:]
    main_ema_derivative = np.diff(main_ema_values)
    main_ema_2nd_derivative = np.diff(main_ema_derivative)

    if (0 > ref_ema_derivative_avg > ref_ema_derivative[-1]
            and main_ema_2nd_derivative[-2] < 0
            and main_ema_2nd_derivative[-1] < 0):
        return Signal.SELL

    if (0 < ref_ema_derivative_avg < ref_ema_derivative[-1]
            and main_ema_2nd_derivative[-2] > 0
            and main_ema_2nd_derivative[-1] > 0):
        return Signal.BUY
    
    return Signal.NONE

    


