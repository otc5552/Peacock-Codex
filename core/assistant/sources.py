"""
مصادر المساعد: الإيميل والتقويم.

الإيميل بيتقري بـ IMAP (مكتبة بايثون القياسية، بيشتغل مع جيميل وأوتلوك وأي مزود).
التقويم بيتقري من ملف ICS أو من رابط CalDAV. كل الإعدادات بتتخزن محليًا.
"""
import email
import imaplib
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from . import store

VEVENT = re.compile(r"BEGIN:VEVENT(.*?)END:VEVENT", re.S)


# ── الإيميل ──────────────────────────────────────────────────────────────────
class EmailSource:
    def __init__(self, host, user, password=None, port=993, mailbox="INBOX"):
        self.host = host
        self.user = user
        self.password = password or os.environ.get("PEACOCK_EMAIL_PASSWORD", "")
        self.port = int(port)
        self.mailbox = mailbox

    def configured(self):
        return bool(self.host and self.user and self.password)

    def fetch_recent(self, limit=10):
        """آخر الرسائل: المرسل والموضوع والتاريخ وأول سطر."""
        if not self.configured():
            raise ValueError("إعدادات الإيميل ناقصة (المضيف أو المستخدم أو كلمة السر).")
        messages = []
        client = imaplib.IMAP4_SSL(self.host, self.port)
        try:
            client.login(self.user, self.password)
            client.select(self.mailbox, readonly=True)
            status, data = client.search(None, "ALL")
            if status != "OK":
                return messages
            ids = data[0].split()[-int(limit):]
            for message_id in reversed(ids):
                status, payload = client.fetch(message_id, "(RFC822)")
                if status != "OK" or not payload:
                    continue
                raw = payload[0][1]
                parsed = email.message_from_bytes(raw)
                body = ""
                if parsed.is_multipart():
                    for part in parsed.walk():
                        if part.get_content_type() == "text/plain":
                            body = (part.get_payload(decode=True) or b"").decode("utf-8", "replace")
                            break
                else:
                    body = (parsed.get_payload(decode=True) or b"").decode("utf-8", "replace")
                messages.append({
                    "from": parsed.get("From", ""),
                    "subject": parsed.get("Subject", ""),
                    "date": parsed.get("Date", ""),
                    "snippet": " ".join(body.split())[:200],
                })
        finally:
            try:
                client.logout()
            except Exception:
                pass
        return messages


# ── التقويم ──────────────────────────────────────────────────────────────────
def _parse_ics_datetime(value):
    value = str(value or "").strip()
    for fmt in ("%Y%m%dT%H%M%SZ", "%Y%m%dT%H%M%S", "%Y%m%d"):
        try:
            parsed = datetime.strptime(value, fmt)
            return parsed.replace(tzinfo=timezone.utc) if fmt.endswith("Z") else parsed
        except ValueError:
            continue
    return None


class CalendarSource:
    def __init__(self, path=None, url=None):
        self.path = path
        self.url = url

    def configured(self):
        return bool(self.path or self.url)

    def _read(self):
        if self.path:
            return Path(self.path).expanduser().read_text(encoding="utf-8", errors="replace")
        if self.url:
            import urllib.request

            with urllib.request.urlopen(self.url, timeout=30) as response:
                return response.read().decode("utf-8", "replace")
        raise ValueError("مفيش تقويم متظبط.")

    def events(self, limit=20):
        """الأحداث القادمة من ملف ICS."""
        text = self._read()
        events = []
        for block in VEVENT.findall(text):
            fields = {}
            for line in block.splitlines():
                if ":" in line:
                    key, _, value = line.partition(":")
                    fields[key.split(";")[0].strip().upper()] = value.strip()
            start = _parse_ics_datetime(fields.get("DTSTART"))
            if not start:
                continue
            events.append({
                "summary": fields.get("SUMMARY", "(بدون عنوان)"),
                "start": start.isoformat(),
                "start_ts": start.timestamp(),
                "location": fields.get("LOCATION", ""),
            })
        events.sort(key=lambda item: item["start_ts"])
        return events[:limit]

    def next_events(self, hours=48):
        moment = datetime.now().timestamp()
        return [event for event in self.events(200)
                if moment <= event["start_ts"] <= moment + hours * 3600]


# ── الإعدادات المحلية ────────────────────────────────────────────────────────
def save_settings(settings):
    import json

    path = store.home() / "sources.json"
    path.write_text(json.dumps(settings, ensure_ascii=False, indent=1), encoding="utf-8")
    return str(path)


def load_settings():
    import json

    path = store.home() / "sources.json"
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
