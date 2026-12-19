"""اختبارات أتمتة الجهاز: تصنيف الخطورة، سجل التدقيق، والأوامر."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.automation import apps, policy, screen, shell


class TestPolicy(unittest.TestCase):
    def test_ordinary_steps_are_safe(self):
        for action, payload in [
            ("click", {"x": 10, "y": 20}),
            ("type", {"text": "hello"}),
            ("keys", {"keys": "ctrl+s"}),
            ("focus", {"title": "Notepad"}),
            ("shell", {"command": "dir"}),
            ("shell", {"command": "Get-Process"}),
        ]:
            self.assertEqual(policy.classify(action, payload)["risk"], "safe", action)

    def test_deletion_needs_confirmation(self):
        commands = [
            "rm -rf /tmp/x",
            "rm notes.txt",
            "Remove-Item C:\\data\\x.txt",
            "Remove-Item -Recurse C:\\data",
            "del report.docx",
            "rd /s /q C:\\temp",
            "Clear-RecycleBin -Force",
            "git clean -fdx",
            "rmdir old",
        ]
        for command in commands:
            verdict = policy.classify("shell", {"command": command})
            self.assertEqual(verdict["risk"], "confirm", command)

    def test_sending_needs_confirmation(self):
        # مرحلة الأمان الأولى: Shell برة قائمة القراءة بيستنى موافقة
        self.assertEqual(
            policy.classify("shell", {"command": "echo pay 25"})["risk"], "safe")
        self.assertEqual(
            policy.classify(
                "shell",
                {"command": "powershell -Command \"Send-MailMessage -To a@b.c\""},
            )["risk"],
            "confirm",
        )

    def test_unknown_action_needs_confirmation(self):
        self.assertEqual(policy.classify("format_disk", {})["risk"], "confirm")


class TestAudit(unittest.TestCase):
    def test_every_action_is_logged(self):
        before = len(policy.recent(200))
        policy.log("click", {"x": 1, "y": 2}, ok=True, output="ضغط")
        entries = policy.recent(200)
        self.assertEqual(len(entries), before + 1)
        self.assertEqual(entries[-1]["action"], "click")
        self.assertTrue(entries[-1]["ok"])

    def test_log_file_is_jsonl(self):
        policy.log("type", {"text": "abc"})
        path = policy.audit_path()
        self.assertTrue(path.is_file())
        with path.open(encoding="utf-8") as handle:
            last = handle.read().strip().splitlines()[-1]
        self.assertIn('"action"', last)


class TestShell(unittest.TestCase):
    def test_safe_command_runs(self):
        result = shell.run("echo hello-automation")
        self.assertTrue(result["ok"])
        self.assertIn("hello-automation", result["output"])

    def test_deletion_is_refused(self):
        with self.assertRaises(PermissionError):
            shell.run("rm -rf /tmp/definitely-not-there")

    def test_timeout_is_reported(self):
        result = shell.run("sleep 3", timeout=1, approved=True)
        self.assertEqual(result["exit_code"], 124)


class TestScreen(unittest.TestCase):
    def test_screenshot_matches_the_platform(self):
        """ويندوز وماك عندهم شاشة دايماً؛ لينكس من غير DISPLAY لازم يرفض بوضوح."""
        if sys.platform.startswith(("win", "darwin")) or os.environ.get("DISPLAY"):
            shot = screen.screenshot()
            self.assertTrue(os.path.isfile(shot["path"]))
        else:
            with self.assertRaises(RuntimeError):
                screen.screenshot()


class TestWindows(unittest.TestCase):
    def test_list_windows_returns_a_list(self):
        self.assertIsInstance(apps.list_windows(), list)


if __name__ == "__main__":
    unittest.main()
