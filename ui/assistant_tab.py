"""تاب المساعد الشخصي: محادثة، تذكيرات، ومشاريع ومهام — كله محلي."""
import os
import threading

from PyQt5.QtCore import QThread, Qt, pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMessageBox,
                             QPushButton, QTextEdit, QVBoxLayout, QWidget)

from core.assistant import Assistant
from core.providers import chat_providers
from ui.styles import Theme


class AssistantWorker(QThread):
    """بينفذ طلب المساعد في الخلفية عشان الواجهة ماتتجمّدش."""

    done = pyqtSignal(dict)
    failed = pyqtSignal(str)

    def __init__(self, assistant, text):
        super().__init__()
        self.assistant = assistant
        self.text = text

    def run(self):
        try:
            self.done.emit(self.assistant.handle(self.text))
        except Exception as exc:
            self.failed.emit(f"{type(exc).__name__}: {exc}")


class AssistantTab(QWidget):
    confirm_needed = pyqtSignal(str, str)

    def __init__(self):
        super().__init__()
        self.assistant = None
        self.worker = None
        self._confirm_answer = False
        self._confirm_answered = threading.Event()
        self._confirm_lock = threading.Lock()
        self.confirm_needed.connect(self._ask_confirmation)
        self._build()
        self._connect_provider()
        self.refresh_panels()

    # ── الواجهة ─────────────────────────────────────────────────────────────
    def _build(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)

        left = QVBoxLayout()
        left.setSpacing(10)

        title = QLabel("المساعد الشخصي")
        title.setFont(QFont("Segoe UI", 13, QFont.Bold))
        title.setStyleSheet(f"color: {Theme.TEXT_PRIMARY}; border: none;")
        left.addWidget(title)

        hint = QLabel("ذاكرة محلية، تذكيرات بتشتغل لوحدها، ومشاريع بتتابع لحد ما تخلص. مفيش حاجة بتطلع من جهازك غير نداءات الموديل.")
        hint.setWordWrap(True)
        hint.setStyleSheet(f"color: {Theme.TEXT_SECONDARY}; border: none; font-size: 12px;")
        left.addWidget(hint)

        self.transcript = QTextEdit()
        self.transcript.setReadOnly(True)
        self.transcript.setStyleSheet(f"""
            QTextEdit {{
                background: {Theme.BG_CODE};
                color: {Theme.TEXT_PRIMARY};
                border: 1px solid {Theme.BORDER};
                border-radius: 10px;
                padding: 10px;
                font-size: 13px;
            }}
        """)
        left.addWidget(self.transcript, 1)

        row = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText("كلّمه: فكرني بعد 10 دقايق بكذا، أو اطلب حاجة كبيرة وهو هيفككها خطوات")
        self.input.setStyleSheet(f"""
            QLineEdit {{
                background: {Theme.BG_INPUT};
                color: {Theme.TEXT_PRIMARY};
                border: 1px solid {Theme.BORDER};
                border-radius: 10px;
                padding: 10px;
                font-size: 13px;
            }}
            QLineEdit:focus {{ border: 1px solid {Theme.PRIMARY}; }}
        """)
        self.input.returnPressed.connect(self.send)
        row.addWidget(self.input, 1)

        self.send_btn = QPushButton("إرسال")
        self.send_btn.setCursor(Qt.PointingHandCursor)
        self.send_btn.setStyleSheet(f"""
            QPushButton {{
                background: {Theme.PRIMARY};
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px 18px;
                font-weight: 700;
            }}
            QPushButton:hover {{ background: {Theme.PRIMARY_DARK}; }}
            QPushButton:disabled {{ background: {Theme.BORDER}; color: {Theme.TEXT_LIGHT}; }}
        """)
        self.send_btn.clicked.connect(self.send)
        row.addWidget(self.send_btn)
        left.addLayout(row)
        layout.addLayout(left, 1)

        side = QVBoxLayout()
        side.setSpacing(8)

        self.reminders_title = QLabel("التذكيرات")
        self.reminders_title.setStyleSheet(f"color: {Theme.TEXT_PRIMARY}; border: none; font-weight: 700;")
        side.addWidget(self.reminders_title)

        self.reminders_list = QListWidget()
        self.reminders_list.setStyleSheet(f"""
            QListWidget {{
                background: {Theme.BG_CANVAS};
                color: {Theme.TEXT_PRIMARY};
                border: 1px solid {Theme.BORDER};
                border-radius: 10px;
                padding: 6px;
            }}
        """)
        self.reminders_list.setFixedWidth(280)
        side.addWidget(self.reminders_list, 1)

        self.todos_title = QLabel("المشاريع والمهام")
        self.todos_title.setStyleSheet(f"color: {Theme.TEXT_PRIMARY}; border: none; font-weight: 700;")
        side.addWidget(self.todos_title)

        self.todos_list = QListWidget()
        self.todos_list.setStyleSheet(self.reminders_list.styleSheet())
        self.todos_list.setFixedWidth(280)
        side.addWidget(self.todos_list, 1)

        layout.addLayout(side)

    # ── التشغيل ─────────────────────────────────────────────────────────────
    def _connect_provider(self):
        try:
            from core.providers.openai_compatible import OpenAICompatibleProvider

            active = chat_providers.get_active() or {}
            provider_id = active.get("provider")
            model = active.get("model")
            specs = chat_providers.provider_specs().get(provider_id) or {}
            if not specs:
                return
            provider = OpenAICompatibleProvider(
                provider_id, specs.get("name", provider_id), specs.get("base_url", ""),
                specs.get("api_key_env", ""), models=specs.get("models") or [],
                default_model=model, models_url=specs.get("models_url"),
            )
            from core.agent.loop import AgentLoop

            def runner(step):
                loop = AgentLoop(provider, model, on_event=lambda event: None, max_steps=3,
                                 confirm=self._confirm_from_worker)
                result = loop.run(step) or {}
                if not result.get("ok"):
                    raise RuntimeError(result.get("final") or "الخطوة فشلت من غير تفاصيل")
                return result.get("final") or "تم"

            self.assistant = Assistant(provider=provider, model=model, runner=runner,
                                       on_event=lambda entry: None)
            self.assistant.start_scheduler()
        except Exception as exc:
            self.append("النظام", f"المساعد اشتغل من غير مزود: {exc}")

    def _confirm_from_worker(self, name, args):
        """يتنادى من خيط الشغل: يعرض سؤال التأكيد في الواجهة ويستنى الرد."""
        from core.agent.loop import AgentLoop

        with self._confirm_lock:
            self._confirm_answer = False
            self._confirm_answered.clear()
            self.confirm_needed.emit(name, AgentLoop._brief(args))
            self._confirm_answered.wait(timeout=300)
            return self._confirm_answer

    def _ask_confirmation(self, name, summary):
        answer = QMessageBox.question(
            self,
            "تأكيد تنفيذ",
            f"المساعد عايز ينفذ أداة خطرة:\n{name}({summary})\n\nتوافق؟",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        self._confirm_answer = answer == QMessageBox.Yes
        self._confirm_answered.set()

    def send(self):
        if self.worker is not None and self.worker.isRunning():
            return
        text = self.input.text().strip()
        if not text:
            return
        if self.assistant is None:
            self.append("النظام", "مفيش مزود متظبط. ظبط المزود من تاب النماذج الأول.")
            return
        self.input.clear()
        self.append("أنت", text)
        self.send_btn.setEnabled(False)
        self.input.setEnabled(False)
        self.worker = AssistantWorker(self.assistant, text)
        self.worker.done.connect(self.on_reply)
        self.worker.failed.connect(lambda message: self.append("خطأ", message))
        self.worker.finished.connect(self._worker_finished)
        self.worker.start()

    def _worker_finished(self):
        self.send_btn.setEnabled(True)
        self.input.setEnabled(True)

    def on_reply(self, result):
        self.append("المساعد", result.get("reply", ""))
        self.refresh_panels()

    def append(self, who, text):
        color = Theme.PRIMARY if who == "المساعد" else Theme.TEXT_SECONDARY
        safe = str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.transcript.append(
            f'<div style="margin-bottom:8px"><b style="color:{color}">{who}:</b> '
            f'<span style="color:{Theme.TEXT_PRIMARY}">{safe}</span></div>')
        self.transcript.verticalScrollBar().setValue(self.transcript.verticalScrollBar().maximum())

    def refresh_panels(self):
        if self.assistant is None:
            return
        self.reminders_list.clear()
        for item in self.assistant.reminders.pending()[:20]:
            import time

            when = time.strftime("%m-%d %H:%M", time.localtime(item["due_at"]))
            self.reminders_list.addItem(f"{when} — {item['text'][:60]}")
        if not self.reminders_list.count():
            self.reminders_list.addItem("مفيش تذكيرات")

        self.todos_list.clear()
        for project in self.assistant.projects.projects("open")[:5]:
            self.todos_list.addItem(f"◈ {project['name']}")
        for todo in self.assistant.projects.todos("open")[:15]:
            self.todos_list.addItem(f"• {todo['title'][:55]}")
        if not self.todos_list.count():
            self.todos_list.addItem("مفيش مهام مفتوحة")
