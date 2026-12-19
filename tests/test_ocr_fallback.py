"""OCR: نتيجة فاضية من باك إند ما توقفش المحاولة عند الباقي."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.automation import ocr


class OcrFallbackTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.image = Path(self.tmp.name) / "sample.png"
        self.image.write_bytes(b"fake")

    def tearDown(self):
        self.tmp.cleanup()

    def test_empty_result_falls_through_to_next_backend(self):
        with mock.patch.object(ocr, "_order", return_value=["windows", "rapidocr"]), \
                mock.patch.object(ocr, "_windows", return_value=""), \
                mock.patch.object(ocr, "_rapidocr", return_value="نص عربي مقروء"):
            result = ocr.read_text(str(self.image))
        self.assertTrue(result["ok"])
        self.assertEqual(result["backend"], "rapidocr")
        self.assertIn("عربي", result["text"])

    def test_all_empty_is_failure_with_reasons(self):
        with mock.patch.object(ocr, "_order", return_value=["windows"]), \
                mock.patch.object(ocr, "_windows", return_value="  "):
            result = ocr.read_text(str(self.image))
        self.assertFalse(result["ok"])
        self.assertIn("صفر", result["error"])


if __name__ == "__main__":
    unittest.main()
