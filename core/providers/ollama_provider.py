
from core.providers.base_provider import BaseProvider

from core.models.ollama_client import OllamaClient


class OllamaProvider(BaseProvider):

    def __init__(self):

        self.client = OllamaClient()

    def generate(
        self,
        prompt,
        model="qwen2.5-coder:14b"
    ):

        return self.client.generate(
            model,
            prompt
        )
