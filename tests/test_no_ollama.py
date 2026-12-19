"""ضمان إن Ollama اتشال بالكامل: مش معروض، مش قابل للاختيار، ومش الافتراضي."""
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.providers import chat_providers
from core.providers.provider_manager import ProviderManager

SEARCH_DIRS = ("core", "ui", "backend", "peacock_cli")


class TestOllamaIsGone(unittest.TestCase):
    def test_no_ollama_references_in_the_source(self):
        offenders = []
        for folder in SEARCH_DIRS:
            for path in (ROOT / folder).rglob("*.py"):
                if "__pycache__" in str(path):
                    continue
                text = path.read_text(encoding="utf-8", errors="replace")
                if "ollama" in text.lower():
                    offenders.append(str(path.relative_to(ROOT)))
        self.assertEqual(offenders, [], "لسه فيه كود بيتكلم عن Ollama")

    def test_nvidia_is_the_default_provider(self):
        self.assertEqual(chat_providers.DEFAULT_ACTIVE["provider"], "nvidia")

    def test_nvidia_and_openrouter_are_the_first_two(self):
        specs = list(chat_providers.provider_specs())
        self.assertEqual(specs[:2], ["nvidia", "openrouter"])
        self.assertNotIn("ollama", specs)

    def test_manager_does_not_offer_ollama(self):
        self.assertNotIn("ollama", ProviderManager().names())

    def test_old_config_pointing_at_ollama_falls_back_to_nvidia(self):
        stored = {"active": {"provider": "ollama", "model": "qwen2.5-coder:14b"}, "providers": {}}
        with mock.patch.object(chat_providers, "_read_file", return_value=stored):
            config = chat_providers.load_config()
        self.assertEqual(config["active"]["provider"], "nvidia")

    def test_every_provider_needs_an_api_key(self):
        # مفيش مزود محلي من غير مفتاح بعد ما اتشال Ollama
        for provider_id, spec in chat_providers.provider_specs().items():
            self.assertTrue(spec.get("api_key_env"), provider_id)


if __name__ == "__main__":
    unittest.main()
