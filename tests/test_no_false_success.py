"""اختبارات منع النجاح الكاذب: مفيش ok من غير تحقق فعلي."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("PEACOCK_HOME", tempfile.mkdtemp(prefix="peacock-test-home-"))

from core.agent import tools as agent_tools
from core.agent.coding import CodingSession
from core.agent.loop import AgentLoop
from core.agent.project import ProjectSession
from core.assistant.planner import make_plan, parse_plan
from core.multi_agent.agent_manager import AgentManager
from core.providers.base_provider import ProviderError
from core.providers.openai_compatible import OpenAICompatibleProvider


class EmptyProvider:
    def generate(self, prompt, model=None, timeout=None):
        return ""


class FailingProvider:
    def generate(self, prompt, model=None, timeout=None):
        raise ProviderError("المزود واقع")


class ScriptProvider:
    """بيرجع ردود جاهزة بالترتيب حسب نوع البرومبت."""
    def __init__(self, code="print('hi')"):
        self.code = code

    def generate(self, prompt, model=None, timeout=None):
        return f"```python\n{self.code}\n```"


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.saved = agent_tools.WORKSPACE
        agent_tools.WORKSPACE = Path(self.tmp.name)

    def tearDown(self):
        agent_tools.WORKSPACE = self.saved
        self.tmp.cleanup()


class TestCodingSession(WorkspaceTest):
    def test_no_code_is_failure(self):
        result = CodingSession(EmptyProvider(), "m", max_attempts=2).run("اعمل حاجة")
        self.assertFalse(result["ok"])

    def test_provider_failure_is_failure(self):
        result = CodingSession(FailingProvider(), "m", max_attempts=2).run("اعمل حاجة")
        self.assertFalse(result["ok"])

    def test_working_code_succeeds(self):
        result = CodingSession(ScriptProvider(), "m", max_attempts=2).run("اطبع hi")
        self.assertTrue(result["ok"], result)
        self.assertTrue(Path(result["path"]).is_file())

    def test_run_python_reports_exit_code(self):
        output = agent_tools.run_python("import sys; sys.exit(3)")
        self.assertIn("كود الخروج: 3", output)
        self.assertIn("فشل", output)

    def test_pdf_with_angle_brackets(self):
        output = agent_tools.create_pdf("t.pdf", "A < B & C", ["x < y"], ["a & b"])
        self.assertIn("تم إنشاء", output)


class TestProjectSession(WorkspaceTest):
    def _project(self, files):
        project = Path(self.tmp.name) / "proj"
        project.mkdir(exist_ok=True)
        for name, content in files.items():
            target = project / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        return project

    def test_zero_tests_is_failure(self):
        project = self._project({"test_empty.py": "x = 1\n"})
        session = ProjectSession(provider=None, model="m", install=False)
        code, _output, _cmd = session._run_tests(project, ["test_empty.py"])
        self.assertNotEqual(code, 0)

    def test_underscore_test_files_run(self):
        project = self._project({
            "calc.py": "def add(a, b):\n    return a + b\n",
            "calc_test.py": (
                "import unittest\nfrom calc import add\n\n"
                "class T(unittest.TestCase):\n"
                "    def test_add(self):\n        self.assertEqual(add(1, 2), 3)\n"
            ),
        })
        session = ProjectSession(provider=None, model="m", install=False)
        code, output, _cmd = session._run_tests(project, ["calc_test.py"])
        self.assertEqual(code, 0, output)

    def test_repair_cannot_modify_tests(self):
        project = self._project({"test_core.py": "x = 1\n", "core.py": "x = 1\n"})

        class RepairProvider:
            def generate(self, prompt, model=None, timeout=None):
                return json.dumps({"files": [
                    {"path": "test_core.py", "content": "# weakened\n"},
                ]})

        session = ProjectSession(provider=RepairProvider(), model="m", install=False)
        applied = session._repair(project, "req", "cmd", 1, "failure")
        self.assertFalse(applied)
        self.assertEqual((project / "test_core.py").read_text(encoding="utf-8"), "x = 1\n")

    def test_missing_planned_files_is_failure(self):
        plan = {"project": "demo", "files": [
            {"path": "main.py", "purpose": "entry"},
            {"path": "tests/test_main.py", "purpose": "tests"},
        ]}
        session = ProjectSession(provider=EmptyProvider(), model="m", install=False)
        result = session.run("ابني مشروع", plan=plan)
        self.assertFalse(result["ok"])


class TestAgentLoop(WorkspaceTest):
    def test_provider_error_is_failure(self):
        class Bad:
            def chat_with_tools(self, messages, tools, model=None, timeout=None):
                return {"ok": False, "error": "down"}

        result = AgentLoop(Bad(), "m").run("اعمل ملف وورد فيه خطة درس")
        self.assertFalse(result["ok"])

    def test_empty_final_is_failure(self):
        class Empty:
            def chat_with_tools(self, messages, tools, model=None, timeout=None):
                return {"ok": True, "message": {"content": ""}}

        result = AgentLoop(Empty(), "m").run("اعمل ملف وورد فيه خطة درس")
        self.assertFalse(result["ok"])

    def test_failed_artifact_not_listed(self):
        class Writer:
            def __init__(self):
                self.calls = 0

            def chat_with_tools(self, messages, tools, model=None, timeout=None):
                self.calls += 1
                if self.calls == 1:
                    return {"ok": True, "message": {"content": "", "tool_calls": [{
                        "id": "1",
                        "function": {"name": "create_docx", "arguments": json.dumps(
                            {"path": "../escape.docx", "title": "x"})},
                    }]}}
                return {"ok": True, "message": {"content": "خلصت"}}

        result = AgentLoop(Writer(), "m", confirm=lambda n, a: True).run(
            "اعمل ملف وورد فيه خطة درس")
        self.assertEqual(result["artifacts"], [])


class TestProviderContract(unittest.TestCase):
    def test_missing_key_raises(self):
        provider = OpenAICompatibleProvider(
            "x", "X", "https://example.invalid", "PEACOCK_MISSING_KEY_XYZ")
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("PEACOCK_MISSING_KEY_XYZ", None)
            with self.assertRaises(ProviderError):
                provider.generate("hi", "m", timeout=5)

    def test_planner_rejects_malformed_steps(self):
        self.assertIsNone(parse_plan('{"steps": "abc"}'))
        plan = parse_plan(json.dumps({"steps": [f"خطوة {i}" for i in range(100)]}))
        self.assertLessEqual(len(plan["steps"]), 12)

    def test_planner_provider_failure_propagates(self):
        with self.assertRaises(ProviderError):
            make_plan("طلب كبير", FailingProvider(), "m")


class TestMultiAgentHonesty(unittest.TestCase):
    def test_placeholder_does_not_claim_success(self):
        result = AgentManager().execute("build app")
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "placeholder")
        self.assertFalse(result["tests"]["success"])
        self.assertEqual(result["build"]["status"], "not_built")
        self.assertEqual(result["deploy"]["status"], "not_deployed")


if __name__ == "__main__":
    unittest.main()
