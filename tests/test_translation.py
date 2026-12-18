"""اختبارات الترجمة بمزود وهمي — من غير أي نداء شبكة."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.i18n import translate


class FakeProvider:
    def __init__(self, reply="Hello there"):
        self.reply = reply
        self.calls = []

    def generate(self, prompt, model, timeout=None):
        self.calls.append({"prompt": prompt, "model": model})
        return self.reply


class TestTranslate(unittest.TestCase):
    def test_returns_provider_reply(self):
        provider = FakeProvider("Hello there")
        self.assertEqual(translate("أهلاً", target="en", provider=provider), "Hello there")

    def test_prompt_names_the_target_language(self):
        provider = FakeProvider("Bonjour")
        translate("أهلاً", target="fr", provider=provider)
        self.assertIn("Français", provider.calls[0]["prompt"])

    def test_empty_text_raises(self):
        with self.assertRaises(ValueError):
            translate("   ", target="en", provider=FakeProvider())

    def test_missing_provider_raises(self):
        with self.assertRaises(ValueError):
            translate("أهلاً", target="en", provider=None)

    def test_empty_reply_raises(self):
        with self.assertRaises(ValueError):
            translate("أهلاً", target="en", provider=FakeProvider(""))


if __name__ == "__main__":
    unittest.main()
