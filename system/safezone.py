import numpy as np
from common.enumerations import Signal, BarPriceType
from indicator.directional import Directional
from indicator.ma import MovingAverage


class SafeZoneLevels:
    def __init__(self, psl: float, ptp: float, dist_price_psl: float, dist_price_ptp: float):
        self._psl = psl
        self._ptp = ptp
        self._dist_price_psl = dist_price_psl
        self._dist_price_ptp = dist_price_ptp

    @property
    def possible_stop_loss(self):
        return self._psl

    @property
    def possible_take_profit(self):
        return self._ptp

    @property
    def dist_price_psl(self):
        return self._dist_price_psl

    @property
    def dist_price_ptp(self):
        return self._dist_price_ptp


class SafeZoneSystem:

    def __init__(self, ma: MovingAverage, directional: Directional):
        """
        This system methods to obtain possible levels to set stop losses and take profits.
        The computation is done using MovingAverage excursion (PTPs) and penetration (PSLs).
        """
        self._ma = ma
        self._directional = directional
        self._chart = ma.chart

    def get_possible_levels(self, signal_type: Signal) -> SafeZoneLevels:
        """
        Computes possible levels (possible stop loss and take profit) given a Signal (BUY or SELL).
        """
        if signal_type != Signal.BUY and signal_type != Signal.SELL:
            raise ValueError('Error computing possible SafeZone levels: BUY or SELL trading_signal required, {} provided'
                             .format(signal_type))

        ma = self._ma.values.to_numpy()
        current_price = self._chart.get_last_bar_price(BarPriceType.CLOSE)
        atr = self._directional.ATR.iloc[-1]
        highs = self._chart.get_prices(BarPriceType.HIGH).to_numpy()
        lows = self._chart.get_prices(BarPriceType.LOW).to_numpy()

        upexcs = highs - ma
        upexcs = upexcs[upexcs > 0]
        upexcs_mu = None
        upexcs_std = None
        if len(upexcs) > 0:
            upexcs_mu = np.mean(upexcs)
            upexcs_std = np.std(upexcs)

        downexcs = ma - lows
        downexcs = downexcs[downexcs > 0]
        downexcs_mu = None
        downexcs_std = None
        if len(downexcs) > 0:
            downexcs_mu = np.mean(downexcs)
            downexcs_std = np.std(downexcs)

        delta_ma = np.diff(ma[-2:])[0]
        ma_forecast = ma[-1] + delta_ma
        if signal_type == Signal.BUY:
            starting_point = current_price if current_price < ma_forecast else ma_forecast
            psl = starting_point - ((downexcs_mu + 2 * downexcs_std) if downexcs_mu is not None else atr)
            ptp = starting_point + ((upexcs_mu + 2 * upexcs_std) if upexcs_mu is not None else atr)
        else:
            starting_point = current_price if current_price > ma_forecast else ma_forecast
            psl = starting_point + ((upexcs_mu + 2 * upexcs_std) if upexcs_mu is not None else atr)
            ptp = starting_point - (downexcs_mu + 2 * downexcs_std if downexcs_mu is not None else atr)

        dist_price_psl = np.abs(psl - starting_point)
        dist_price_ptp = np.abs(ptp - starting_point)

        return SafeZoneLevels(psl, ptp, dist_price_psl=dist_price_psl, dist_price_ptp=dist_price_ptp)
