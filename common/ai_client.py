from abc import ABC

from common.enumerations import AIClientRole


class AILLMClient(ABC):
    def get_completions(self, prompt: str, role: AIClientRole) -> str:
        pass
