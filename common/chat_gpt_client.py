from openai import OpenAI

from common.ai_client import AILLMClient
from common.enumerations import OpenAIModels, AIClientRole


class ChatGPTClient(AILLMClient):

    def __init__(self, open_ai_client: OpenAI):
        self._open_ai_client = open_ai_client

    def get_completions(self, prompt: str, role: AIClientRole) -> str:
        prompt = {
            "role": role.value,
            "content": prompt
        }

        completions = self._open_ai_client.chat.completions.create(
            model=OpenAIModels.GPT_3_5_TURBO.value,
            messages=[prompt]
        )

        return completions.choices[0].message.content
