"""
تذكيرات ومهام مجدولة بتشتغل لوحدها في وقتها — من ثريد مستقل،
فبتفضل شغالة والتطبيق في شريط النظام أو من غير ما حد يفتح المحادثة.
"""
import threading
import time
import traceback

from . import store


def parse_when(text):
    """يحوّل نص زي 'بعد 10 دقايق' أو 'بكرة الساعة 9' لعدد دقايق من دلوقتي."""
    text = str(text or "").strip().lower()
    import re

    match = re.search(r"بعد\s*(\d+)\s*(دقيق|دقايق|دقيقه|دقيقة|ساع|ساعات|ساعة|ثاني|ثواني)", text)
    if match:
        amount = int(match.group(1))
        unit = match.group(2)
        if unit.startswith("ث"):
            return amount / 60.0
        if unit.startswith("ساع"):
            return amount * 60.0
        return float(amount)
    match = re.search(r"(\d+)\s*(دقيق|دقايق|دقيقه|دقيقة|ساع|ساعات|ساعة)", text)
    if match:
        amount = int(match.group(1))
        return amount * 60.0 if match.group(2).startswith("ساع") else float(amount)
    return None


class Reminders:
    def __init__(self):
        self._thread = None
        self._stop = threading.Event()
        self.handler = None
        self.on_event = None

    # ── الإضافة والقراءة ────────────────────────────────────────────────────
    def add(self, text, minutes_from_now, repeat_minutes=None):
        text = str(text or "").strip()
        if not text:
            raise ValueError("مفيش نص للتذكير.")
        minutes = float(minutes_from_now)
        if minutes < 0:
            raise ValueError("الوقت لازم يكون في المستقبل.")
        due = store.now() + minutes * 60
        with store.connect() as connection:
            cursor = connection.execute(
                "INSERT INTO reminders (text, due_at, repeat_minutes, status, created_at) "
                "VALUES (?, ?, ?, 'pending', ?)",
                (text, due, repeat_minutes, store.now()))
            return {"id": cursor.lastrowid, "text": text, "due_at": due}

    def pending(self):
        with store.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM reminders WHERE status = 'pending' ORDER BY due_at").fetchall()
        return [dict(row) for row in rows]

    def history(self, limit=20):
        with store.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM reminders WHERE status != 'pending' ORDER BY due_at DESC LIMIT ?",
                (limit,)).fetchall()
        return [dict(row) for row in rows]

    def cancel(self, reminder_id):
        with store.connect() as connection:
            connection.execute("UPDATE reminders SET status = 'cancelled' WHERE id = ?",
                               (reminder_id,))

    def due(self, at=None):
        moment = at if at is not None else store.now()
        with store.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM reminders WHERE status = 'pending' AND due_at <= ? ORDER BY due_at",
                (moment,)).fetchall()
        return [dict(row) for row in rows]

    # ── التشغيل ─────────────────────────────────────────────────────────────
    def fire_due(self):
        """ينفذ التذكيرات اللي وقتها جه. بيرجع اللي اتفعل."""
        fired = []
        for reminder in self.due():
            result = ""
            try:
                if self.handler is not None:
                    result = self.handler(reminder["text"]) or ""
            except Exception as exc:
                result = f"فشل التنفيذ: {type(exc).__name__}: {exc}"
                traceback.print_exc()
            with store.connect() as connection:
                connection.execute(
                    "UPDATE reminders SET status = 'fired', fired_at = ?, result = ? WHERE id = ?",
                    (store.now(), str(result)[:2000], reminder["id"]))
                if reminder.get("repeat_minutes"):
                    connection.execute(
                        "INSERT INTO reminders (text, due_at, repeat_minutes, status, created_at) "
                        "VALUES (?, ?, ?, 'pending', ?)",
                        (reminder["text"], store.now() + reminder["repeat_minutes"] * 60,
                         reminder["repeat_minutes"], store.now()))
                connection.execute(
                    "INSERT INTO events (kind, body, created_at) VALUES ('reminder', ?, ?)",
                    (f"{reminder['text']} -> {str(result)[:500]}", store.now()))
            entry = {"id": reminder["id"], "text": reminder["text"], "result": str(result)}
            fired.append(entry)
            if self.on_event:
                try:
                    self.on_event(entry)
                except Exception:
                    pass
        return fired

    def start(self, handler, on_event=None, interval=2.0):
        """يشغّل حلقة الفحص في الخلفية. بترجع فورًا."""
        self.handler = handler
        self.on_event = on_event
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()

        def loop():
            while not self._stop.is_set():
                try:
                    self.fire_due()
                except Exception:
                    traceback.print_exc()
                self._stop.wait(interval)

        self._thread = threading.Thread(target=loop, name="peacock-reminders", daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=3)
            self._thread = None

    def running(self):
        return bool(self._thread and self._thread.is_alive())
