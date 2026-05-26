from typing import Optional

from common.enumerations import Signal


class OpenTradeTriggerDecision:
    def __init__(self, signal: Signal, sl: Optional[float] = None, tp: Optional[float] = None):
        self.signal = signal
        self.sl = sl
        self.tp = tp
