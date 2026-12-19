"""اختبارات جلسات ذاكرة المحادثات (إصلاحات V2)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.memory.memory import Memory, default_memory_file


class TestMemorySessions(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = str(Path(self.tmp.name) / "nested" / "memory.json")
        self.memory = Memory(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_session_lifecycle(self):
        created = self.memory.ensure_session("s1", "محادثة جديدة")
        self.assertEqual(created["id"], "s1")
        # ensure مرة تانية ما يعملش نسخة مكررة
        self.memory.ensure_session("s1", "محادثة جديدة")
        self.assertEqual(len(self.memory.list_sessions()), 1)

        self.assertTrue(self.memory.rename_session("s1", "  مشروع بيكوك  "))
        self.assertEqual(self.memory.list_sessions()[0]["title"], "مشروع بيكوك")

        self.assertFalse(self.memory.rename_session("missing", "عنوان"))
        self.assertFalse(self.memory.rename_session("s1", "   "))

        self.assertTrue(self.memory.delete_session("s1"))
        self.assertFalse(self.memory.delete_session("s1"))
        self.assertEqual(self.memory.list_sessions(), [])

    def test_message_history_is_not_truncated(self):
        long_text = "أ" * 500
        self.memory.ensure_session("s1")
        self.memory.save_message("s1", "user", long_text)
        history = self.memory.get_conversation_history("s1")
        self.assertEqual(history[-1]["content"], long_text)

    def test_two_instances_do_not_clobber_each_other(self):
        other = Memory(self.path)
        self.memory.ensure_session("from-first", "الأولى")
        # النسخة التانية اتعملت قبل ما الأولى تحفظ؛ حفظها ما يمسحش جلسة الأولى
        other.save_message("from-first", "user", "سلام")
        ids = {s["id"] for s in other.list_sessions()}
        self.assertIn("from-first", ids)
        self.assertEqual(other.get_conversation_history("from-first")[-1]["content"], "سلام")

    def test_default_location_honours_peacock_home(self):
        with mock.patch.dict(os.environ, {"PEACOCK_HOME": self.tmp.name}):
            self.assertEqual(default_memory_file(), Path(self.tmp.name) / "memory.json")
            memory = Memory()
            self.assertEqual(memory.memory_file, Path(self.tmp.name) / "memory.json")
            self.assertTrue(memory.memory_file.exists())

    def test_legacy_memory_json_is_migrated(self):
        legacy_dir = Path(self.tmp.name) / "cwd"
        legacy_dir.mkdir()
        (legacy_dir / "memory.json").write_text(
            json.dumps({"sessions": [{"id": "old", "title": "قديمة"}], "messages": []}),
            encoding="utf-8",
        )
        target = Path(self.tmp.name) / "home" / "memory.json"
        with mock.patch("core.memory.memory.Path.cwd", return_value=legacy_dir):
            memory = Memory(str(target))
        self.assertEqual([s["id"] for s in memory.list_sessions()], ["old"])


if __name__ == "__main__":
    unittest.main()
