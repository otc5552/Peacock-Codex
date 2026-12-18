"""اختبارات إعداد المصادر وقراءة الإيميل بمزود وهمي."""
import imaplib
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ["PEACOCK_HOME"] = tempfile.mkdtemp(prefix="peacock-sources-test-")

from core.assistant import sources

RAW_MESSAGE = (
    "From: Mona <mona@example.com>\r\n"
    "Subject: Monthly report\r\n"
    "Date: Fri, 19 Dec 2026 10:00:00 +0200\r\n"
    "Content-Type: text/plain; charset=utf-8\r\n"
    "\r\n"
    "The report is ready.\r\n"
).encode("utf-8")


class FakeIMAP:
    def __init__(self, *args, **kwargs):
        self.selected = None

    def login(self, user, password):
        self.user = user
        return ("OK", [b"logged in"])

    def select(self, mailbox, readonly=False):
        self.selected = mailbox
        return ("OK", [b"1"])

    def search(self, charset, criteria):
        return ("OK", [b"1"])

    def fetch(self, message_id, parts):
        return ("OK", [(b"1 (RFC822 {10}", RAW_MESSAGE)])

    def logout(self):
        return ("BYE", [b""])


class TestConfig(unittest.TestCase):
    def test_guess_host_for_known_providers(self):
        self.assertEqual(sources.guess_imap_host("a@gmail.com"), ("imap.gmail.com", 993))
        self.assertEqual(sources.guess_imap_host("a@outlook.com"), ("outlook.office365.com", 993))
        self.assertIsNone(sources.guess_imap_host("a@unknown-domain.test"))

    def test_configure_email_keeps_secret_out_of_settings(self):
        result = sources.configure_email("someone@gmail.com", "app-password-value")
        self.assertEqual(result["host"], "imap.gmail.com")
        settings_text = (sources.store.home() / "sources.json").read_text(encoding="utf-8")
        self.assertNotIn("app-password-value", settings_text)
        secrets_text = (sources.store.home() / "secrets.json").read_text(encoding="utf-8")
        self.assertIn("app-password-value", secrets_text)

    def test_configure_email_rejects_bad_address(self):
        with self.assertRaises(ValueError):
            sources.configure_email("not-an-email", "x")

    def test_configure_email_needs_host_for_unknown_domain(self):
        with self.assertRaises(ValueError):
            sources.configure_email("a@unknown-domain.test", "x")

    def test_status_reports_what_is_missing(self):
        settings = sources.load_settings()
        settings.pop("calendar", None)
        sources.save_settings(settings)
        state = sources.status()
        self.assertTrue(state["email"]["configured"])
        self.assertFalse(state["calendar"]["configured"])
        self.assertTrue(state["calendar"]["needs"])

    def test_calendar_config_ics_file(self):
        with tempfile.NamedTemporaryFile("w", suffix=".ics", delete=False) as handle:
            handle.write("BEGIN:VCALENDAR\nEND:VCALENDAR\n")
            path = handle.name
        result = sources.configure_calendar(ics_path=path)
        self.assertEqual(result["kind"], "ics_file")
        self.assertIsNotNone(sources.calendar_source())

    def test_calendar_config_requires_a_source(self):
        with self.assertRaises(ValueError):
            sources.configure_calendar()


class TestFetch(unittest.TestCase):
    def test_fetch_recent_parses_messages(self):
        source = sources.EmailSource("imap.gmail.com", "a@gmail.com", password="x")
        with mock.patch.object(imaplib, "IMAP4_SSL", FakeIMAP):
            messages = source.fetch_recent(limit=1)
        self.assertEqual(len(messages), 1)
        self.assertIn("Monthly report", messages[0]["subject"])
        self.assertIn("mona@example.com", messages[0]["from"])

    def test_fetch_without_password_raises(self):
        source = sources.EmailSource("imap.gmail.com", "a@gmail.com", password="")
        with self.assertRaises(ValueError):
            source.fetch_recent()


if __name__ == "__main__":
    unittest.main()
