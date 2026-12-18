"""اختبارات المساعد الشخصي: الذاكرة، التذكيرات، المشاريع، التفكيك، والمصادر."""
import os
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TEMP = tempfile.mkdtemp(prefix="peacock-assistant-test-")
os.environ["PEACOCK_HOME"] = _TEMP

from core.assistant import Assistant, CalendarSource, Memory, Projects, Reminders
from core.assistant.planner import execute, parse_plan
from core.assistant.reminders import parse_when


class TestMemory(unittest.TestCase):
    def setUp(self):
        self.memory = Memory()

    def test_remembers_and_recalls_arabic(self):
        self.memory.remember("اسم المستخدم", "اسمي مصطفى فرغلي", kind="fact")
        found = self.memory.recall("اسمي ايه؟")
        self.assertTrue(found)
        self.assertEqual(found[0]["subject"], "اسم المستخدم")

    def test_preferences_come_back_for_preference_questions(self):
        self.memory.remember("تفضيل الرد", "بحب الردود القصيرة والمباشرة", kind="preference")
        found = self.memory.recall("ازاي تحب ترد عليا")
        self.assertIn("تفضيل الرد", [fact["subject"] for fact in found])

    def test_unrelated_question_returns_nothing(self):
        self.assertEqual(self.memory.recall("الطقس في القاهرة النهاردة"), [])

    def test_context_block_is_empty_without_matches(self):
        self.assertEqual(self.memory.context_block("سؤال مالوش علاقة"), "")

    def test_extract_stores_only_personal_statements(self):
        saved = self.memory.extract_and_store("اسمي مصطفى وبشتغل على بيكوك كودكس")
        self.assertTrue(saved)
        self.assertEqual(self.memory.extract_and_store("ايه الطقس؟"), [])


class TestReminders(unittest.TestCase):
    def test_parse_when(self):
        self.assertEqual(parse_when("بعد 10 دقايق"), 10.0)
        self.assertEqual(parse_when("بعد 30 ثانية"), 0.5)
        self.assertEqual(parse_when("بعد ساعتين"), None)
        self.assertIsNone(parse_when("بكرة الصبح"))

    def test_fires_when_due(self):
        reminders = Reminders()
        item = reminders.add("راجع التقرير", minutes_from_now=0)
        fired = []
        reminders.handler = lambda text: fired.append(text) or "اتنفذ"
        result = reminders.fire_due()
        self.assertTrue(any(entry["id"] == item["id"] for entry in result))
        self.assertEqual(fired, ["راجع التقرير"])
        self.assertNotIn(item["id"], [entry["id"] for entry in reminders.pending()])

    def test_future_reminder_does_not_fire(self):
        reminders = Reminders()
        item = reminders.add("بعد شوية", minutes_from_now=30)
        self.assertFalse(any(entry["id"] == item["id"] for entry in reminders.fire_due()))

    def test_scheduler_thread_fires_on_its_own(self):
        reminders = Reminders()
        fired = []
        reminders.add("تذكير مجدول", minutes_from_now=0)
        reminders.start(lambda text: fired.append(text) or "تم", interval=0.2)
        deadline = time.time() + 5
        while time.time() < deadline and not fired:
            time.sleep(0.1)
        reminders.stop()
        self.assertEqual(fired, ["تذكير مجدول"])
        self.assertFalse(reminders.running())


class TestProjects(unittest.TestCase):
    def test_project_and_todo_lifecycle(self):
        projects = Projects()
        projects.add_project("Peacock Codex")
        todo_id = projects.add_todo("تظبيط المزود", project="Peacock Codex")
        self.assertIn("تظبيط المزود", projects.summary())
        projects.complete(todo_id)
        self.assertNotIn("تظبيط المزود", projects.summary())

    def test_overdue_todos_show_up_as_follow_ups(self):
        projects = Projects()
        projects.add_todo("متأخرة", due_at=time.time() - 60)
        self.assertTrue(projects.follow_ups()["due"])


class TestPlanner(unittest.TestCase):
    def test_parse_plan(self):
        plan = parse_plan('{"steps": ["أ", "ب"], "done_when": "خلص"}')
        self.assertEqual(plan["steps"], ["أ", "ب"])

    def test_execute_collects_results_and_failures(self):
        def runner(step):
            if step == "ب":
                raise RuntimeError("فشل")
            return f"عملت {step}"

        results = execute({"steps": ["أ", "ب"]}, runner)
        self.assertTrue(results[0]["ok"])
        self.assertFalse(results[1]["ok"])
        self.assertIn("فشل", results[1]["output"])


class TestSources(unittest.TestCase):
    def test_calendar_reads_ics(self):
        with tempfile.NamedTemporaryFile("w", suffix=".ics", delete=False, encoding="utf-8") as handle:
            handle.write("BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:اجتماع\n"
                         "DTSTART:20261219T120000Z\nEND:VEVENT\nEND:VCALENDAR\n")
            path = handle.name
        events = CalendarSource(path).events()
        self.assertEqual(events[0]["summary"], "اجتماع")

    def test_email_without_settings_raises(self):
        from core.assistant.sources import EmailSource

        with self.assertRaises(ValueError):
            EmailSource("", "").fetch_recent()


class TestAssistant(unittest.TestCase):
    def test_chat_without_provider_still_records(self):
        assistant = Assistant(provider=None, model=None)
        result = assistant.chat("اسمي مصطفى")
        self.assertEqual(result["kind"], "chat")
        self.assertTrue(assistant.memory.all())

    def test_reminder_request_creates_a_reminder(self):
        assistant = Assistant(provider=None, model=None)
        result = assistant.chat("فكرني بعد 15 دقيقة أراجع التقرير")
        self.assertEqual(result["kind"], "reminder-created")
        self.assertIn("أراجع التقرير", [item["text"] for item in assistant.reminders.pending()])

    def test_big_request_runs_steps_through_runner(self):
        seen = []

        def runner(step):
            seen.append(step)
            return f"نفذت: {step}"

        assistant = Assistant(provider=None, model=None, runner=runner)
        long_request = ("اعمل خطة لتنظيم المشروع على خطوات: راجع الملفات، "
                        "رتّب المجلدات، واكتب تقرير باللي اتعمل، وبعدها ابعتلي ملخص")
        result = assistant.handle(long_request)
        self.assertEqual(result["kind"], "plan")
        self.assertTrue(seen)
        self.assertTrue(all(step["ok"] for step in result["results"]))


if __name__ == "__main__":
    unittest.main()
