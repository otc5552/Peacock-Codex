"""اختبارات التحديث داخل التطبيق: الفحص، العرض، التنزيل والتحقق، والتثبيت."""
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["PEACOCK_HOME"] = tempfile.mkdtemp(prefix="peacock-updater-test-")

from core import __version__, updates

ASSET_BYTES = b"peacock-installer-payload" * 1000
ASSET_SHA = hashlib.sha256(ASSET_BYTES).hexdigest()


def release_payload(tag, with_asset=True):
    return {
        "tag_name": tag,
        "body": "إصلاح التحديث التلقائي",
        "assets": [
            {"name": "PeacockCodex-win64.zip", "size": 10, "browser_download_url": "https://example.invalid/a.zip"},
            {"name": "PeacockCodex-Setup.exe", "size": len(ASSET_BYTES),
             "digest": "sha256:" + ASSET_SHA,
             "browser_download_url": "https://example.invalid/setup.exe"},
        ] if with_asset else [],
    }


class FakeResponse(io.BytesIO):
    def __init__(self, payload):
        super().__init__(json.dumps(payload).encode("utf-8"))
        self.headers = {}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class CheckTests(unittest.TestCase):
    def test_newer_version_is_detected_and_installer_picked(self):
        with mock.patch("urllib.request.urlopen", return_value=FakeResponse(release_payload("v9.9.9"))):
            info = updates.check()
        self.assertTrue(info["update_available"])
        self.assertEqual(info["latest"], "v9.9.9")
        self.assertEqual(info["asset_name"], "PeacockCodex-Setup.exe")
        self.assertEqual(info["asset_size"], len(ASSET_BYTES))
        self.assertEqual(info["asset_digest"], "sha256:" + ASSET_SHA)

    def test_same_version_is_not_an_update(self):
        with mock.patch("urllib.request.urlopen", return_value=FakeResponse(release_payload("v" + __version__))):
            info = updates.check()
        self.assertFalse(info["update_available"])

    def test_release_without_asset_is_not_offered(self):
        with mock.patch("urllib.request.urlopen", return_value=FakeResponse(release_payload("v9.9.9", with_asset=False))):
            info = updates.check()
        self.assertFalse(info["update_available"])
        self.assertEqual(info["download_url"], "")

    def test_network_error_is_reported_not_raised(self):
        with mock.patch("urllib.request.urlopen", side_effect=OSError("no route")):
            info = updates.check()
        self.assertEqual(info["update_available"], False)
        self.assertIn("no route", info["error"])


class PromptTests(unittest.TestCase):
    def setUp(self):
        updates.save_state({})
        self.info = {"update_available": True, "latest": "v9.9.9"}

    def test_no_update_means_no_prompt(self):
        self.assertFalse(updates.should_prompt({"update_available": False, "latest": "v9.9.9"}))

    def test_fresh_update_prompts(self):
        self.assertTrue(updates.should_prompt(self.info))

    def test_declining_same_version_stops_nagging(self):
        updates.record_decline(self.info)
        self.assertFalse(updates.should_prompt(self.info))

    def test_asking_again_after_the_interval(self):
        now = 1_000_000.0
        updates.record_decline(self.info, now=now)
        self.assertFalse(updates.should_prompt(self.info, now=now + 3600))
        self.assertTrue(updates.should_prompt(self.info, now=now + 25 * 3600))

    def test_newer_version_than_the_declined_one_prompts_again(self):
        updates.record_decline(self.info)
        newer = {"update_available": True, "latest": "v9.9.10"}
        self.assertTrue(updates.should_prompt(newer))


class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="peacock-update-dl-")
        self.source = os.path.join(self.dir, "source.bin")
        with open(self.source, "wb") as handle:
            handle.write(ASSET_BYTES)

    def test_download_verifies_size_and_digest(self):
        target = os.path.join(self.dir, "out", "setup.exe")
        seen = []
        path = updates.download(
            "file://" + self.source, target,
            expected_size=len(ASSET_BYTES),
            expected_digest="sha256:" + ASSET_SHA,
            progress=lambda done, total: seen.append((done, total)))
        self.assertEqual(path, target)
        with open(path, "rb") as handle:
            self.assertEqual(handle.read(), ASSET_BYTES)
        self.assertTrue(seen)
        self.assertEqual(seen[-1][0], len(ASSET_BYTES))

    def test_wrong_size_fails_and_leaves_nothing_behind(self):
        target = os.path.join(self.dir, "bad", "setup.exe")
        with self.assertRaises(ValueError):
            updates.download("file://" + self.source, target, expected_size=len(ASSET_BYTES) + 1)
        self.assertFalse(os.path.exists(target))
        self.assertFalse(os.path.exists(target + ".part"))

    def test_wrong_digest_fails_and_leaves_nothing_behind(self):
        target = os.path.join(self.dir, "badsha", "setup.exe")
        with self.assertRaises(ValueError):
            updates.download("file://" + self.source, target, expected_digest="sha256:" + "0" * 64)
        self.assertFalse(os.path.exists(target))
        self.assertFalse(os.path.exists(target + ".part"))

    def test_update_now_reports_download_failure_plainly(self):
        info = {"update_available": True, "latest": "v9.9.9",
                "download_url": "file://" + os.path.join(self.dir, "missing.exe"),
                "asset_name": "setup.exe", "asset_size": 0, "asset_digest": ""}
        result = updates.update_now(info)
        self.assertFalse(result["ok"])
        self.assertIn("التنزيل فشل", result["reason"])


class InstallTests(unittest.TestCase):
    def test_installer_command_is_silent_and_restarts_the_app(self):
        with mock.patch.object(updates.os, "name", "nt"):
            command = updates.installer_command(r"C:\Users\x\setup.exe")
        self.assertEqual(command[0], r"C:\Users\x\setup.exe")
        self.assertIn("/SILENT", command)
        self.assertIn("/CLOSEAPPLICATIONS", command)

    def test_installer_is_windows_only(self):
        with mock.patch.object(updates.os, "name", "posix"):
            self.assertIsNone(updates.installer_command("/tmp/setup.exe"))

    def test_apply_update_on_non_windows_says_so(self):
        result = updates.apply_update("/tmp/setup.exe")
        self.assertFalse(result["ok"])
        self.assertIn("ويندوز", result["reason"])

    def test_apply_update_launches_the_installer(self):
        with mock.patch.object(updates.os, "name", "nt"), \
                mock.patch("subprocess.Popen") as popen:
            result = updates.apply_update(r"C:\tmp\setup.exe")
        self.assertTrue(result["ok"])
        popen.assert_called_once()

    def test_failed_launch_is_reported(self):
        with mock.patch.object(updates.os, "name", "nt"), \
                mock.patch("subprocess.Popen", side_effect=OSError("denied")):
            result = updates.apply_update(r"C:\tmp\setup.exe")
        self.assertFalse(result["ok"])
        self.assertIn("denied", result["reason"])

    def test_data_dir_is_outside_the_install_dir(self):
        from core.assistant import store
        self.assertEqual(updates.user_data_dir(), str(store.home()))
        self.assertTrue(str(updates.state_path()).startswith(updates.user_data_dir()))


INFO = {
    "current": "2.0.0", "latest": "v2.0.1-windows", "update_available": True,
    "download_url": "https://example.invalid/PeacockCodex-Setup.exe",
    "asset_name": "PeacockCodex-Setup.exe", "asset_size": 123,
    "asset_digest": "sha256:" + "1" * 64, "notes": "أول إصلاح\nتاني إصلاح", "error": "",
}


class FakeMessageBox:
    """بديل لـ QMessageBox عشان نختبر قرار المستخدم من غير نافذة حقيقية."""
    AcceptRole = "accept"
    RejectRole = "reject"
    Yes = 1
    No = 0
    Information = 1
    Warning = 2
    click_role = "reject"
    messages = []
    last = None

    def __init__(self, parent=None, *args, **kwargs):
        self.title = ""
        self.text = ""
        self.info = ""
        self.detailed = ""
        self.by_role = {}
        self.default = None
        self._clicked = None
        FakeMessageBox.last = self

    def setWindowTitle(self, text):
        self.title = text

    def setIcon(self, icon):
        pass

    def setText(self, text):
        self.text = text

    def setInformativeText(self, text):
        self.info = text

    def setDetailedText(self, text):
        self.detailed = text

    def addButton(self, text, role):
        token = (text, role)
        self.by_role[role] = token
        return token

    def setDefaultButton(self, button):
        self.default = button

    def exec_(self):
        self._clicked = self.by_role.get(FakeMessageBox.click_role)
        return 0

    def clickedButton(self):
        return self._clicked

    @classmethod
    def warning(cls, parent, title, text):
        cls.messages.append(("warning", title, text))
        return cls.No

    @classmethod
    def information(cls, parent, title, text):
        cls.messages.append(("information", title, text))
        return cls.No

    @classmethod
    def question(cls, *args, **kwargs):
        return cls.No


class UpdaterUiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PyQt5.QtWidgets import QApplication

        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        updates.save_state({})
        FakeMessageBox.click_role = "reject"
        FakeMessageBox.messages = []

    def _window(self):
        from ui import main_window

        with mock.patch.object(updates, "check", return_value=dict(INFO)):
            return main_window.MainWindow()

    def test_tray_menu_has_a_check_for_updates(self):
        from PyQt5.QtWidgets import QSystemTrayIcon

        with mock.patch.object(QSystemTrayIcon, "isSystemTrayAvailable", return_value=True), \
                mock.patch.object(QSystemTrayIcon, "show", lambda self: None):
            window = self._window()
        try:
            labels = [action.text() for action in window.tray_menu.actions()]
            self.assertTrue(any("التحديثات" in label for label in labels), labels)
        finally:
            window.deleteLater()

    def test_prompt_shows_version_and_what_changed(self):
        window = self._window()
        try:
            with mock.patch("PyQt5.QtWidgets.QMessageBox", FakeMessageBox):
                window._show_update_prompt(json.dumps(INFO, ensure_ascii=False))
            box = FakeMessageBox.last
            self.assertIn("v2.0.1-windows", box.text)
            self.assertIn("2.0.0", box.text)
            # كل رقم إصدار معزول باتجاهه، وفي سطر لوحده، ومفيش أقواس حواليه
            self.assertIn("\u2066v2.0.1-windows\u2069", box.text)
            self.assertIn("\u20662.0.0\u2069", box.text)
            self.assertNotIn("(", box.text)
            self.assertNotIn(")", box.text)
            self.assertEqual(len(box.text.split("\n")), 2)
            self.assertIn("أول إصلاح", box.info)
            self.assertIn("حدّث الآن", box.by_role["accept"][0])
            self.assertIn("لاحقًا", box.by_role["reject"][0])
            self.assertEqual(box.default, box.by_role["accept"])
        finally:
            window.deleteLater()

    def test_later_records_the_decline_and_does_not_install(self):
        window = self._window()
        try:
            calls = []
            window._run_update = lambda info: calls.append(info)
            with mock.patch("PyQt5.QtWidgets.QMessageBox", FakeMessageBox):
                window._show_update_prompt(json.dumps(INFO, ensure_ascii=False))
            self.assertEqual(calls, [])
            self.assertEqual(updates.load_state()["skipped"]["version"], "v2.0.1-windows")
            self.assertFalse(updates.should_prompt(INFO))
        finally:
            window.deleteLater()

    def test_update_now_starts_the_download(self):
        window = self._window()
        try:
            calls = []
            window._run_update = lambda info: calls.append(info)
            FakeMessageBox.click_role = "accept"
            with mock.patch("PyQt5.QtWidgets.QMessageBox", FakeMessageBox):
                window._show_update_prompt(json.dumps(INFO, ensure_ascii=False))
            self.assertEqual(calls[0]["latest"], "v2.0.1-windows")
            self.assertEqual(updates.load_state().get("skipped"), None)
        finally:
            window.deleteLater()

    def test_failed_update_says_so_and_keeps_the_app_running(self):
        window = self._window()
        try:
            quit_calls = []
            window._quit_app = lambda: quit_calls.append(True)
            with mock.patch.object(updates, "update_now",
                                   return_value={"ok": False, "reason": "التنزيل فشل: URLError"}), \
                    mock.patch("PyQt5.QtWidgets.QMessageBox", FakeMessageBox):
                window._run_update(dict(INFO))
            self.assertEqual(quit_calls, [])
            self.assertTrue(FakeMessageBox.messages)
            kind, title, text = FakeMessageBox.messages[0]
            self.assertEqual(kind, "warning")
            self.assertIn("URLError", text)
            self.assertIn("زي ما هو", text)
        finally:
            window.deleteLater()

    def test_successful_update_quits_so_the_installer_can_replace_files(self):
        window = self._window()
        try:
            quit_calls = []
            window._quit_app = lambda: quit_calls.append(True)
            done = {"ok": True, "path": "/tmp/x.exe", "size": 123,
                    "version": "v2.0.1-windows", "command": ["x.exe", "/SILENT"]}
            with mock.patch.object(updates, "update_now", return_value=done), \
                    mock.patch("PyQt5.QtWidgets.QMessageBox", FakeMessageBox):
                window._run_update(dict(INFO))
            self.assertEqual(quit_calls, [True])
            self.assertIn("v2.0.1-windows", FakeMessageBox.messages[0][2])
        finally:
            window.deleteLater()


class DataSurvivesUpdateTests(unittest.TestCase):
    """بيانات المستخدم لازم تعيش برة مجلد التثبيت، عشان المثبّت ما يمسحهاش."""

    def test_provider_config_lives_in_user_data_dir(self):
        from core.assistant import store
        from core.providers import chat_providers

        path = chat_providers.config_path()
        self.assertEqual(path, store.home() / "chat_providers.json")
        install_dir = os.path.dirname(os.path.dirname(os.path.abspath(chat_providers.__file__)))
        self.assertFalse(str(path).startswith(install_dir))

    def test_saving_providers_writes_to_user_data_dir(self):
        from core.assistant import store
        from core.providers import chat_providers

        legacy = chat_providers.LEGACY_CONFIG_PATH
        before = legacy.stat().st_mtime if legacy.exists() else None
        chat_providers.set_active("openrouter", "google/gemma-4-31b-it:free")
        saved = store.home() / "chat_providers.json"
        self.assertTrue(saved.is_file())
        self.assertEqual(chat_providers.get_active()["provider"], "openrouter")
        after = legacy.stat().st_mtime if legacy.exists() else None
        self.assertEqual(before, after, "الإعداد ما اتكتبش جوه مجلد التثبيت")

    def test_projects_folder_is_in_user_data_dir(self):
        from core.assistant import store
        from core.tools import PROJECT_ROOT, Tools, _user_projects_dir

        self.assertEqual(_user_projects_dir(), store.home() / "projects")
        self.assertFalse(Path(Tools.PROJECTS_DIR).is_relative_to(PROJECT_ROOT / "projects"))

    def test_old_config_in_the_install_dir_is_migrated(self):
        from core.assistant import store
        from core.providers import chat_providers

        user_file = store.home() / "chat_providers.json"
        if user_file.exists():
            user_file.unlink()
        legacy = chat_providers.LEGACY_CONFIG_PATH
        original = legacy.read_text(encoding="utf-8") if legacy.exists() else None
        legacy.parent.mkdir(parents=True, exist_ok=True)
        legacy.write_text(json.dumps({"active": {"provider": "openrouter", "model": "m"},
                                      "providers": {}}, ensure_ascii=False), encoding="utf-8")
        try:
            self.assertEqual(chat_providers.get_active()["provider"], "openrouter")
            self.assertTrue(user_file.is_file())
        finally:
            if original is None:
                legacy.unlink()
            else:
                legacy.write_text(original, encoding="utf-8")
            if user_file.exists():
                user_file.unlink()


class ReleaseTagTests(unittest.TestCase):
    def test_tag_comes_from_the_version_file(self):
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "release_tag", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                        "packaging", "release_tag.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.tag_for("2.0.1"), "v2.0.1-windows")
        self.assertEqual(module.tag_for("v2.0.1"), "v2.0.1-windows")
        self.assertEqual(module.version_from_source(), __version__)


if __name__ == "__main__":
    unittest.main()
