
from core.providers.ollama_provider import OllamaProvider


class ProviderManager:

    def __init__(self):

        self.providers = {

            "ollama":
            OllamaProvider()
        }

        self.active_provider = "ollama"

    def set_provider(
        self,
        name
    ):

        if name in self.providers:

            self.active_provider = name

    def generate(
        self,
        prompt
    ):

        provider = self.providers[
            self.active_provider
        ]

        return provider.generate(
            prompt
        )
