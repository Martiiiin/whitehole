from abc import ABC, abstractmethod

from common.enumerations import EnterDetectorDecisionAction, PositionManagerDecisionAction
from model.position import Position


class EnterDetectorDecision:
    def __init__(self, d: dict):
        self.action = EnterDetectorDecisionAction.parse(d.get('action'))
        self.sl = d.get('sl')
        self.tp = d.get('tp')

    def __repr__(self):
        return f'action: {self.action}, sl: {self.sl}, tp: {self.tp}'


class PositionManagerDecision:
    def __init__(self, d: dict):
        self.action = PositionManagerDecisionAction.parse(d.get('action'))
        self.sl = d.get('sl')
        self.tp = d.get('tp')

    def __repr__(self):
        return f'action: {self.action}, sl: {self.sl}, tp: {self.tp}'


class EnterDetector(ABC):

    @abstractmethod
    def scan(self) -> EnterDetectorDecision:
        pass


class PositionManager(ABC):

    @abstractmethod
    def determine_action(self, current_position: Position) -> PositionManagerDecision:
        pass
