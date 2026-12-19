"""
مصادر المساعد: الإيميل والتقويم.

الإيميل بيتقري بـ IMAP (مكتبة بايثون القياسية، بيشتغل مع جيميل وأوتلوك وأي مزود).
التقويم بيتقري من ملف ICS أو من رابط CalDAV. كل الإعدادات بتتخزن محليًا.
"""
import email
import imaplib
from email.header import decode_header, make_header
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from . import store

VEVENT = re.compile(r"BEGIN:VEVENT(.*?)END:VEVENT", re.S)


def decode_mime_header(value):
    """يفك ترميز عناوين الإيميل اللي بتيجي مشفرة زي =?UTF-8?B?...?="""
    try:
        return str(make_header(decode_header(str(value or ""))))
    except Exception:
        return str(value or "")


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

    def count(self):
        """عدد الرسائل في الصندوق — يساعد نتأكد إننا قارئين الحساب الصح."""
        if not self.configured():
            raise ValueError("إعدادات الإيميل ناقصة.")
        client = imaplib.IMAP4_SSL(self.host, self.port)
        try:
            client.login(self.user, self.password)
            client.select(self.mailbox, readonly=True)
            status, data = client.search(None, "ALL")
            if status != "OK":
                return 0
            return len(data[0].split())
        finally:
            try:
                client.logout()
            except Exception:
                pass

    def newest(self, limit=5, since=None, mailbox=None):
        """آخر الرسائل مرتبة بالتاريخ، مع إمكانية تحديد صندوق أو تاريخ بداية."""
        return self.fetch_recent(limit=limit, since=since, mailbox=mailbox)

    def newest_date(self, mailbox=None):
        """تاريخ أحدث رسالة في الصندوق — بيتأكد إننا بنقرا حساب حيّ."""
        messages = self.fetch_recent(limit=1, mailbox=mailbox)
        return messages[0]["date"] if messages else ""

    def fetch_recent(self, limit=10, since=None, mailbox=None):
        """آخر الرسائل: المرسل والموضوع والتاريخ وأول سطر."""
        if not self.configured():
            raise ValueError("إعدادات الإيميل ناقصة (المضيف أو المستخدم أو كلمة السر).")
        messages = []
        client = imaplib.IMAP4_SSL(self.host, self.port)
        try:
            client.login(self.user, self.password)
            client.select(mailbox or self.mailbox, readonly=True)
            status, data = client.search(None, f"SINCE {since}" if since else "ALL")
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
                    "from": decode_mime_header(parsed.get("From", "")),
                    "subject": decode_mime_header(parsed.get("Subject", "")),
                    "date": decode_mime_header(parsed.get("Date", "")),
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
            from urllib.parse import urlsplit

            if urlsplit(self.url).scheme not in ("http", "https"):
                raise ValueError("رابط التقويم لازم يكون http أو https.")
            with urllib.request.urlopen(self.url, timeout=30) as response:
                return response.read(5 * 1024 * 1024).decode("utf-8", "replace")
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


# ── الإعداد من التطبيق ──────────────────────────────────────────────────────
SECRETS_FILE = "secrets.json"

# مضيفات IMAP الشائعة، عشان الإعداد يبقى سهل
IMAP_HOSTS = {
    "gmail.com": ("imap.gmail.com", 993),
    "googlemail.com": ("imap.gmail.com", 993),
    "outlook.com": ("outlook.office365.com", 993),
    "hotmail.com": ("outlook.office365.com", 993),
    "live.com": ("outlook.office365.com", 993),
    "yahoo.com": ("imap.mail.yahoo.com", 993),
    "icloud.com": ("imap.mail.me.com", 993),
}


def guess_imap_host(email_address):
    """يخمّن مضيف IMAP من دومين الإيميل. بيرجع None لو مش معروف."""
    domain = str(email_address or "").split("@")[-1].lower().strip()
    return IMAP_HOSTS.get(domain)


def secrets_path():
    return store.home() / SECRETS_FILE


def _write_secrets(data):
    import json
    import os

    path = secrets_path()
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except Exception:
        pass
    return str(path)


def _read_secrets():
    import json

    path = secrets_path()
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def configure_email(address, app_password=None, host=None, port=None):
    """يحفظ إعدادات الإيميل محليًا. كلمة السر بتتخزن في ملف مقفول، مش في sources.json."""
    address = str(address or "").strip()
    if not address or "@" not in address:
        raise ValueError("محتاج عنوان إيميل صحيح.")
    guessed = guess_imap_host(address)
    host = host or (guessed[0] if guessed else "")
    port = int(port or (guessed[1] if guessed else 993))
    if not host:
        raise ValueError("مش عارف مضيف IMAP للدومين ده، محتاج المضيف والمنفذ.")

    settings = load_settings()
    settings.update({
        "imap_host": host,
        "imap_port": port,
        "imap_user": address,
        "email_configured": True,
    })
    save_settings(settings)

    if app_password:
        secrets = _read_secrets()
        secrets["email_password"] = app_password
        _write_secrets(secrets)
    return {"host": host, "port": port, "user": address}


def configure_calendar(ics_path=None, ics_url=None, caldav_url=None,
                       username=None, password=None):
    """يحفظ مصدر التقويم: ملف ICS، أو رابط ICS، أو CalDAV ببياناته."""
    settings = load_settings()
    if ics_path:
        settings["calendar"] = {"kind": "ics_file", "path": ics_path}
    elif ics_url:
        settings["calendar"] = {"kind": "ics_url", "url": ics_url}
    elif caldav_url:
        settings["calendar"] = {"kind": "caldav", "url": caldav_url, "username": username or ""}
        if password:
            secrets = _read_secrets()
            secrets["caldav_password"] = password
            _write_secrets(secrets)
    else:
        raise ValueError("محتاج مسار ICS أو رابط ICS أو رابط CalDAV.")
    save_settings(settings)
    return settings["calendar"]


def email_source():
    """يبني قارئ الإيميل من الإعدادات المحفوظة."""
    settings = load_settings()
    host = settings.get("imap_host")
    user = settings.get("imap_user")
    if not host or not user:
        return None
    password = _read_secrets().get("email_password") or os.environ.get("PEACOCK_EMAIL_PASSWORD", "")
    return EmailSource(host, user, password=password, port=settings.get("imap_port", 993))


def calendar_source():
    """يبني قارئ التقويم من الإعدادات المحفوظة."""
    settings = load_settings()
    config = settings.get("calendar") or {}
    kind = config.get("kind")
    if kind == "ics_file":
        return CalendarSource(path=config.get("path"))
    if kind == "ics_url":
        return CalendarSource(url=config.get("url"))
    if kind == "caldav":
        return CalDAVSource(url=config.get("url"), username=config.get("username", ""),
                            password=_read_secrets().get("caldav_password", ""))
    return None


class CalDAVSource(CalendarSource):
    """قراءة تقويم CalDAV ببيانات الدخول، وبيعيد استخدام قراءة ICS."""

    def __init__(self, url, username="", password=""):
        super().__init__(url=url)
        self.username = username
        self.password = password

    def _read(self):
        import base64
        import urllib.request

        from urllib.parse import urlsplit

        parts = urlsplit(self.url or "")
        if parts.scheme != "https" and (parts.hostname or "").lower() not in (
            "localhost", "127.0.0.1", "::1",
        ):
            raise ValueError("CalDAV لازم يكون https عشان بيانات الدخول ما تمشيش مكشوفة.")
        request = urllib.request.Request(self.url, method="GET")
        if self.username:
            token = base64.b64encode(f"{self.username}:{self.password}".encode()).decode()
            request.add_header("Authorization", f"Basic {token}")
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read(5 * 1024 * 1024).decode("utf-8", "replace")


def status():
    """حالة المصادر: إيه المتظبط وإيه الناقص."""
    settings = load_settings()
    secrets = _read_secrets()
    calendar = settings.get("calendar") or {}
    return {
        "email": {
            "configured": bool(settings.get("imap_user") and secrets.get("email_password")),
            "address": settings.get("imap_user") or "",
            "host": settings.get("imap_host") or "",
            "needs": [name for name, value in (
                ("عنوان الإيميل", settings.get("imap_user")),
                ("مضيف IMAP", settings.get("imap_host")),
                ("كلمة السر التطبيقية", secrets.get("email_password")),
            ) if not value],
        },
        "calendar": {
            "configured": bool(calendar.get("kind")),
            "kind": calendar.get("kind") or "",
            "needs": [] if calendar.get("kind") else ["رابط ICS أو CalDAV أو مسار ملف ICS"],
        },
    }
