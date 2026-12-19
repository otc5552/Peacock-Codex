"""إدارة المزودين: المزود النشط من إعدادات التطبيق (NVIDIA أو OpenRouter أو OpenCode)."""

from core.providers import chat_providers
from core.providers.openai_compatible import OpenAICompatibleProvider


class ProviderManager:

    def __init__(self):
        self.providers = {}
        for provider_id, spec in chat_providers.provider_specs().items():
            self.providers[provider_id] = OpenAICompatibleProvider(
                provider_id,
                spec.get("name") or provider_id,
                spec.get("base_url"),
                spec.get("api_key_env"),
                spec.get("models"),
                spec.get("model"),
                spec.get("models_url"),
            )

        active = chat_providers.get_active()
        self.active_provider = active.get("provider")
        if self.active_provider not in self.providers:
            self.active_provider = chat_providers.DEFAULT_ACTIVE["provider"]
        if self.active_provider not in self.providers and self.providers:
            self.active_provider = next(iter(self.providers))
        self.active_model = active.get("model")

    def names(self):
        return list(self.providers)

    def current(self):
        return self.providers[self.active_provider]

    def set_provider(self, name, model=None):
        if name not in self.providers:
            return False
        self.active_provider = name
        self.active_model = model
        chat_providers.set_active(name, model)
        return True

    def models(self, name=None):
        provider = self.providers.get(name or self.active_provider)
        if isinstance(provider, OpenAICompatibleProvider):
            return provider.list_models()
        return []

    def generate(self, prompt, model=None, timeout=None):
        provider = self.providers[self.active_provider]
        return provider.generate(
            prompt,
            model or self.active_model,
            timeout=timeout or 180,
        )
