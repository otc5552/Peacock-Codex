from core.models.ollama_client import OllamaClient
from core.providers.base_provider import BaseProvider, ProviderError


class OllamaProvider(BaseProvider):
    def __init__(self):
        self.client = OllamaClient()

    def generate(self, prompt, model=None, timeout=180):
        try:
            return self.client.generate(model or "qwen2.5-coder:14b", prompt,
                                        timeout=timeout or 180)
        except Exception as exc:
            raise ProviderError(str(exc)) from exc

    def chat_with_tools(self, messages, tools, model=None, timeout=180):
        return self.client.chat_with_tools(
            model or "qwen2.5-coder:14b", messages, tools, timeout=timeout or 180)
