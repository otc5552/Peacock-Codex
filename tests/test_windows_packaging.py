"""ضمان إن نسخة ويندوز فيها سطر الأوامر: peacock.exe في البناء والمثبّت والـ PATH."""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "packaging" / "peacock_codex.spec"
ISS = ROOT / "packaging" / "peacock_codex.iss"
WORKFLOW = ROOT / ".github" / "workflows" / "windows-build.yml"

sys.path.insert(0, str(ROOT))


class TestWindowsBuildHasCli(unittest.TestCase):
    def test_spec_builds_a_console_exe_named_peacock(self):
        spec = SPEC.read_text(encoding="utf-8")
        self.assertIn('name="peacock"', spec)
        self.assertIn("console=True", spec)

    def test_peacock_exe_is_collected_next_to_the_app(self):
        spec = SPEC.read_text(encoding="utf-8")
        collect = spec[spec.index("COLLECT("):]
        self.assertIn("cli_exe", collect)

    def test_spec_collects_cli_command_modules(self):
        # الأوامر بتتحمّل بـ importlib، فمن غير collect_submodules هتضيع من البناء
        spec = SPEC.read_text(encoding="utf-8")
        self.assertIn('_submodules("core", "peacock_cli")', spec)

    def test_installer_adds_the_app_folder_to_the_user_path(self):
        iss = ISS.read_text(encoding="utf-8-sig")
        self.assertIn("ChangesEnvironment=yes", iss)
        self.assertIn('ValueName: "Path"', iss)
        self.assertIn("NeedsAddPath", iss)

    def test_uninstall_removes_the_path_entry(self):
        iss = ISS.read_text(encoding="utf-8-sig")
        self.assertIn("CurUninstallStepChanged", iss)
        self.assertIn("RegWriteExpandStringValue", iss)

    def test_installer_ships_the_cli_and_a_shortcut(self):
        iss = ISS.read_text(encoding="utf-8-sig")
        self.assertIn('#define CliExe "peacock.exe"', iss)
        self.assertIn("{#CliExe}", iss)

    def test_workflow_smoke_tests_peacock_exe(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("peacock.exe", workflow)
        self.assertIn("--version", workflow)


class TestVersionsAgree(unittest.TestCase):
    def test_cli_version_matches_core_version(self):
        from core import __version__ as core_version
        from peacock_cli.main import CLI_VERSION

        self.assertEqual(CLI_VERSION, core_version)

    def test_pyproject_version_matches_core_version(self):
        from core import __version__ as core_version

        text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        match = re.search(r'^version = "([^"]+)"', text, re.MULTILINE)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), core_version)


class TestCliStartsLikeTheFrozenExe(unittest.TestCase):
    """PyInstaller بيشغّل peacock_cli/main.py كسكربت مباشر، مش كـ python -m."""

    def _env(self):
        env = dict(os.environ)
        env["PEACOCK_HOME"] = tempfile.mkdtemp(prefix="peacock-pkg-home-")
        env["PEACOCK_WORKSPACE"] = tempfile.mkdtemp(prefix="peacock-pkg-ws-")
        return env

    def test_entry_script_runs_directly(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "peacock_cli" / "main.py"), "--version"],
            cwd=str(ROOT), env=self._env(), capture_output=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace")[:600])
        self.assertIn(b"Peacock Codex", result.stdout)

    def test_printing_emoji_does_not_crash_on_a_legacy_codepage(self):
        """ده كان بيكسر بناء ويندوز: core.multi_agent بيطبع رموز تعبيرية على stdout بـ cp1252."""
        env = self._env()
        env["PYTHONIOENCODING"] = "cp1252"
        result = subprocess.run(
            [sys.executable, "-c", "import core; print('\\U0001f9e0 Planner Phase')"],
            cwd=str(ROOT), env=env, capture_output=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace")[:600])
        self.assertIn("Planner Phase".encode("utf-8"), result.stdout)

    def test_help_survives_a_legacy_codepage_stdout(self):
        # على ويندوز الـ pipe/الملف بيبقى بترميز النظام؛ لازم العربي ما يوقعش الأمر
        env = self._env()
        env["PYTHONIOENCODING"] = "cp1252"
        result = subprocess.run(
            [sys.executable, "-m", "peacock_cli", "--help"],
            cwd=str(ROOT), env=env, capture_output=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace")[:600])
        self.assertIn(b"peacock", result.stdout)


if __name__ == "__main__":
    unittest.main()
