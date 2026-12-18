"""اختبارات قرار التوجيه والذاكرة — بتشتغل بـ python -m unittest discover -s tests."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.decision import Intent, IntentDetector, LongTermMemory, ShortTermMemory, route


class TestIntentDetector(unittest.TestCase):
    def setUp(self):
        self.detector = IntentDetector()

    def test_arabic_chat(self):
        intent, confidence, _ = self.detector.detect("ازيك عامل ايه النهاردة")
        self.assertEqual(intent, Intent.CHAT)
        self.assertGreater(confidence, 0)

    def test_code_request(self):
        intent, _, _ = self.detector.detect("اكتب كود python لفرز قائمة أرقام")
        self.assertEqual(intent, Intent.CODE)

    def test_search_request(self):
        intent, _, _ = self.detector.detect("ابحث عن سعر الدولار النهاردة")
        self.assertEqual(intent, Intent.SEARCH)

    def test_plan_request(self):
        intent, _, _ = self.detector.detect("اعمل خطة: أولاً البحث ثم الكتابة")
        self.assertEqual(intent, Intent.PLAN)


class TestRouting(unittest.TestCase):
    def test_chat_routes_to_llm(self):
        intent, decision = route("صباح الخير، اخبارك ايه")
        self.assertEqual(intent, Intent.CHAT)
        self.assertEqual(decision.mode, "llm")

    def test_search_routes_to_tool(self):
        _, decision = route("ابحث عن آخر أخبار الذكاء الاصطناعي")
        self.assertEqual(decision.mode, "tool")

    def test_report_routes_to_hybrid(self):
        _, decision = route("اعمل تقرير pdf عن المشروع")
        self.assertEqual(decision.mode, "hybrid")

    def test_confidence_between_zero_and_one(self):
        _, decision = route("اكتب كود python")
        self.assertGreaterEqual(decision.confidence, 0.0)
        self.assertLessEqual(decision.confidence, 1.0)


class TestMemory(unittest.TestCase):
    def test_short_term_keeps_turns(self):
        memory = ShortTermMemory(max_turns=4)
        memory.add("user", "مرحبا")
        memory.add("assistant", "أهلاً")
        messages = memory.get_messages()
        self.assertEqual(len(messages), 2)
        self.assertEqual(messages[0]["content"], "مرحبا")

    def test_short_term_trims(self):
        memory = ShortTermMemory(max_turns=2)
        for index in range(6):
            memory.add("user", f"رسالة {index}")
        self.assertLessEqual(len(memory.get_messages()), 4)

    def test_long_term_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "memory.json")
            memory = LongTermMemory(path)
            memory.store("name", "مصطفى")
            self.assertEqual(memory.recall("name"), "مصطفى")
            again = LongTermMemory(path)
            self.assertEqual(again.recall("name"), "مصطفى")


if __name__ == "__main__":
    unittest.main()
