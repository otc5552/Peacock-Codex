"""اختبارات سطر الأوامر: الأوامر، الـ JSON، وأكواد الخروج."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["PEACOCK_HOME"] = tempfile.mkdtemp(prefix="peacock-cli-home-")
os.environ["PEACOCK_WORKSPACE"] = tempfile.mkdtemp(prefix="peacock-cli-ws-")

from peacock_cli.main import build_parser, main


def run_cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class TestParser(unittest.TestCase):
    def test_help_lists_every_command(self):
        parser = build_parser()
        text = parser.format_help()
        for command in ("ask", "agent", "files", "project", "export", "auto",
                        "memory", "remind", "assistant", "chat", "config"):
            self.assertIn(command, text)

    def test_no_command_is_a_usage_error(self):
        code, out, _ = run_cli()
        self.assertEqual(code, 2)
        self.assertIn("usage", out)

    def test_unknown_command_is_a_usage_error(self):
        with self.assertRaises(SystemExit) as caught:
            run_cli("nonsense")
        self.assertEqual(caught.exception.code, 2)


class TestFiles(unittest.TestCase):
    def test_write_cat_ls_json(self):
        code, out, _ = run_cli("files", "write", "a.txt", "hello", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["bytes"], 5)

        code, out, _ = run_cli("files", "cat", "a.txt")
        self.assertEqual(code, 0)
        self.assertIn("hello", out)

        code, out, _ = run_cli("files", "ls", "--json")
        self.assertEqual(code, 0)
        names = [item["name"] for item in json.loads(out)["items"]]
        self.assertIn("a.txt", names)

    def test_delete_needs_yes(self):
        run_cli("files", "write", "b.txt", "x")
        code, _, err = run_cli("files", "rm", "b.txt")
        self.assertEqual(code, 3)
        self.assertIn("--yes", err)
        code, out, _ = run_cli("files", "rm", "b.txt", "--yes")
        self.assertEqual(code, 0)
        self.assertIn("اتحذف", out)

    def test_path_outside_workspace_is_refused(self):
        code, out, err = run_cli("files", "cat", "/etc/passwd", "--json")
        self.assertEqual(code, 1)
        self.assertIn("error", (out + err).lower())


class TestMemoryAndReminders(unittest.TestCase):
    def test_memory_add_search_list(self):
        code, out, _ = run_cli("memory", "add", "اسمي مصطفى", "--subject", "الاسم", "--json")
        self.assertEqual(code, 0)
        fact_id = json.loads(out)["id"]
        self.assertTrue(fact_id)

        code, out, _ = run_cli("memory", "search", "--query", "اسمي", "--json")
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(out)["facts"])

        code, out, _ = run_cli("memory", "list")
        self.assertEqual(code, 0)
        self.assertIn("مصطفى", out)

    def test_reminder_add_list_cancel(self):
        code, out, _ = run_cli("remind", "add", "راجع التقرير", "--in-minutes", "30", "--json")
        self.assertEqual(code, 0)
        reminder_id = json.loads(out)["id"]

        code, out, _ = run_cli("remind", "list", "--json")
        self.assertEqual(code, 0)
        self.assertIn(reminder_id, [item["id"] for item in json.loads(out)["pending"]])

        code, _, _ = run_cli("remind", "cancel", "--id", str(reminder_id))
        self.assertEqual(code, 0)

    def test_reminder_without_time_is_a_usage_error(self):
        code, _, err = run_cli("remind", "add", "بلا وقت")
        self.assertEqual(code, 2)
        self.assertIn("--in-minutes", err)


class TestExport(unittest.TestCase):
    def test_export_pdf_creates_a_file(self):
        code, out, _ = run_cli("export", "pdf", "cli.pdf", "--title", "تقرير",
                               "--paragraph", "سطر", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertTrue(payload["ok"])
        self.assertIn("cli.pdf", payload["result"])

    def test_export_docx_and_pptx(self):
        self.assertEqual(run_cli("export", "docx", "cli.docx", "--title", "t")[0], 0)
        self.assertEqual(run_cli("export", "pptx", "cli.pptx", "--title", "t", "--slide", "شريحة")[0], 0)


class TestConfig(unittest.TestCase):
    def test_config_show_json_has_the_shared_paths(self):
        code, out, _ = run_cli("config", "show", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["data_dir"], os.environ["PEACOCK_HOME"])
        self.assertIn("email", payload)
        self.assertIn("calendar", payload)

    def test_config_providers_lists_known_ones(self):
        code, out, _ = run_cli("config", "providers", "--json")
        self.assertEqual(code, 0)
        ids = [row["id"] for row in json.loads(out)["providers"]]
        self.assertIn("nvidia", ids)
        self.assertIn("openrouter", ids)


class TestAuto(unittest.TestCase):
    def test_selfcheck_reports_every_item(self):
        code, out, _ = run_cli("auto", "selfcheck", "--json")
        payload = json.loads(out)
        names = [item["check"] for item in payload["results"]]
        for expected in ("screen", "mouse", "keyboard", "windows", "shell", "ocr"):
            self.assertIn(expected, names)
        self.assertIn(code, (0, 1))

    def test_shell_command_runs(self):
        code, out, _ = run_cli("auto", "shell", "--command", "echo cli-shell-ok", "--json")
        self.assertEqual(code, 0)
        self.assertIn("cli-shell-ok", json.loads(out)["output"])


if __name__ == "__main__":
    unittest.main()
