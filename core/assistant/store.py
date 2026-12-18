"""
تخزين محلي لكل حاجة المساعد بيعرفها: ذاكرة، مشاريع، مهام، تذكيرات.
كله في ملف SQLite واحد على جهاز المستخدم، ومفيش أي حاجة بتطلع منه غير نداءات الموديل.
"""
import os
import sqlite3
import time
from pathlib import Path

DEFAULT_HOME = Path.home() / ".peacock-codex"


def home():
    """مجلد بيانات المساعد. قابل للتغيير بـ PEACOCK_HOME (مفيد للاختبارات)."""
    path = Path(os.environ.get("PEACOCK_HOME") or DEFAULT_HOME).expanduser()
    path.mkdir(parents=True, exist_ok=True)
    return path


def db_path():
    return home() / "assistant.db"


SCHEMA = """
CREATE TABLE IF NOT EXISTS facts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL,           -- fact / preference / project / request
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    source TEXT,
    created_at REAL NOT NULL,
    used_at REAL
);
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL DEFAULT 'open',   -- open / done / dropped
    note TEXT,
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS todos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project TEXT,
    title TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',   -- open / done
    due_at REAL,
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS reminders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL,
    due_at REAL NOT NULL,
    repeat_minutes INTEGER,
    status TEXT NOT NULL DEFAULT 'pending', -- pending / fired / cancelled
    created_at REAL NOT NULL,
    fired_at REAL,
    result TEXT
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL,
    body TEXT NOT NULL,
    created_at REAL NOT NULL
);
"""


def connect():
    connection = sqlite3.connect(str(db_path()))
    connection.row_factory = sqlite3.Row
    connection.executescript(SCHEMA)
    return connection


def now():
    return time.time()
