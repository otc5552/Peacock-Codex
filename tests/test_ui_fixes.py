"""اختبارات إصلاحات الواجهة: محرر، نماذج حقيقية، وحقل model في الشات."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("PEACOCK_HOME", tempfile.mkdtemp(prefix="peacock-test-home-"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class EditorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PyQt5.QtWidgets import QApplication

        cls.app = QApplication.instance() or QApplication([])

    def test_set_code_clears_current_file(self):
        from ui.code_editor_tab import CodeEditorTab

        tab = CodeEditorTab()
        tab.current_file = "/tmp/old.py"
        tab.set_code("print('new')")
        self.assertIsNone(tab.current_file)

    def test_run_worker_reports_exit_code(self):
        from ui.code_editor_tab import CodeEditorTab

        tab = CodeEditorTab()
        tab.set_code("raise SystemExit(3)")
        tab.run_code()
        self.assertIsNotNone(tab._run_worker)
        self.assertTrue(tab._run_worker.wait(15000))
        self.app.processEvents()
        self.assertIn("exit code 3", tab.output.toPlainText())
        self.assertTrue(tab._buttons["تشغيل"].isEnabled())


class BackendModelsTest(unittest.TestCase):
    def test_models_endpoint_is_real(self):
        from fastapi.testclient import TestClient

        from backend.app import app

        client = TestClient(app, base_url="http://127.0.0.1")
        response = client.get("/models")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("active", data)
        self.assertIn("providers", data)
        self.assertNotEqual(data.get("models"), ["qwen", "deepseek", "sdxl"])

    def test_chat_request_accepts_model(self):
        from backend.runtime_api import ChatRequest

        request = ChatRequest(message="hi", session_id="s", model="some-model")
        self.assertEqual(request.model, "some-model")


class MainSelfcheckTest(unittest.TestCase):
    def test_selfcheck_flag_handled(self):
        import main as app_main

        original = sys.argv
        try:
            sys.argv = ["main.py", "--selfcheck"]
            code = app_main.main()
        finally:
            sys.argv = original
        self.assertIn(code, (0, 1))


if __name__ == "__main__":
    unittest.main()
