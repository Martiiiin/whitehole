from abc import ABC, abstractmethod
from common.enumerations import Signal, PositionType
from common.open_trader_trigger_decision import OpenTradeTriggerDecision


class OpenTradeTrigger(ABC):
    """
    An OpenTradeTrigger is responsible for deciding whether to open or not a trade, the position type (long or short) and
    the stop loss/take profit.
    """
    def decide(self) -> OpenTradeTriggerDecision:
        pass


class OpenSignalDetector(ABC):
    """
    Base clase for all OpenSignalDetectors. An OpenSignalDetector is responsible for trading oportunities.
    Its scan method returns the trading_signal detected (BUY, SELL or NONE).
    """

    @abstractmethod
    def scan(self) -> Signal:
        pass


class CloseSignalDetector(ABC):
    """
    Base class for all CloseSignalDetectors. Such detectors are responsible for determining when a position should be
    closed. Its should_close method returns either True or False.
    """

    @abstractmethod
    def should_close(self, position_type: PositionType) -> bool:
        pass


class CombinedDetector(OpenSignalDetector):
    """
    Chains the signals fired fired by several OpenSignalDetectors. Returns Signal.NONE when at least one of the
    chained detectors disagrees with the others.
    """
    def __init__(self, *args: OpenSignalDetector):
        super().__init__()
        self._detectors = args

    def scan(self) -> Signal:
        signal = self._detectors[0].scan()
        for detector in self._detectors[1:]:
            current_detector_signal = detector.scan()
            if current_detector_signal != signal:
                return Signal.NONE
        return signal
