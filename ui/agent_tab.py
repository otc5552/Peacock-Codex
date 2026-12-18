import os
import threading

from PyQt5.QtCore import QThread, QUrl, pyqtSignal
from PyQt5.QtGui import QDesktopServices, QFont
from PyQt5.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.agent import tools as agent_tools
from core.agent.loop import AgentLoop
from core.providers.provider_manager import ProviderManager
from ui.styles import Theme

KIND_LABELS = {
    "route": "➜ توجيه",
    "shot": "▣ صورة شاشة",
    "action": "🖱 خطوة جهاز",
    "blocked": "⛔ اتوقفت",
    "step": "◆ تخطيط",
    "tool": "⚙ أداة",
    "verify": "◈ تحقق",
    "attempt": "↻ محاولة",
    "run": "▶ تشغيل",
    "result": "✓ نتيجة",
    "pass": "✓ نجاح",
    "review": "✦ مراجعة",
    "rollback": "↩ تراجع",
    "denied": "✕ مرفوض",
    "error": "! خطأ",
    "limit": "! حد اللفات",
    "final": "■ خلاص",
}


class AgentWorker(QThread):
    event = pyqtSignal(str, str)
    finished_run = pyqtSignal(dict)
    confirm_needed = pyqtSignal(str, str)

    def __init__(self, provider, model, task, parent=None):
        super().__init__(parent)
        self.provider = provider
        self.model = model
        self.task = task
        self._answer = False
        self._answered = threading.Event()

    def confirm(self, name, args):
        self._answer = False
        self._answered.clear()
        summary = AgentLoop._brief(args)
        self.confirm_needed.emit(name, summary)
        self._answered.wait(timeout=300)
        return self._answer

    def answer(self, approved):
        self._answer = bool(approved)
        self._answered.set()

    def run(self):
        loop = AgentLoop(
            self.provider,
            self.model,
            confirm=self.confirm,
            on_event=lambda entry: self.event.emit(entry["kind"], entry["text"]),
        )
        try:
            result = loop.run(self.task)
        except Exception as exc:
            message = f"الوكيل وقع: {type(exc).__name__}: {exc}"
            self.event.emit("error", message)
            result = {"ok": False, "final": message, "steps": [], "artifacts": []}
        self.finished_run.emit(result)


class AgentTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.worker = None
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {Theme.BG_CANVAS};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QLabel("الوكيل")
        title.setFont(QFont("Segoe UI", 15, QFont.Bold))
        title.setStyleSheet(f"color: {Theme.TEXT_PRIMARY};")
        layout.addWidget(title)

        hint = QLabel("اكتب الطلب مرة واحدة: الوكيل يخطط، ينفذ بالأدوات، ويوريك كل خطوة. الملفات بتتحفظ في مجلد العمل.")
        hint.setWordWrap(True)
        hint.setStyleSheet(f"color: {Theme.TEXT_SECONDARY};")
        layout.addWidget(hint)

        frame = QFrame()
        frame.setStyleSheet(self._panel_style())
        frame_layout = QVBoxLayout(frame)
        frame_layout.setContentsMargins(16, 16, 16, 16)
        frame_layout.setSpacing(10)

        self.task_input = QTextEdit()
        self.task_input.setPlaceholderText(
            "مثال: اعمل ملف Word فيه خطة درس عن دورة الماء، وملف PowerPoint 3 شرائح عن نفس الموضوع."
        )
        self.task_input.setMinimumHeight(80)
        self.task_input.setMaximumHeight(120)
        self.task_input.setStyleSheet(self._field_style())
        frame_layout.addWidget(self.task_input)

        buttons = QHBoxLayout()
        buttons.setSpacing(10)
        self.run_btn = QPushButton("نفّذ")
        self.run_btn.clicked.connect(self.start_task)
        self.run_btn.setStyleSheet(self._button_style())
        self.run_btn.setMinimumHeight(38)
        self.run_btn.setMinimumWidth(140)

        self.clear_btn = QPushButton("مسح السجل")
        self.clear_btn.clicked.connect(self.clear_trace)
        self.clear_btn.setStyleSheet(self._secondary_button_style())
        self.clear_btn.setMinimumHeight(38)
        self.clear_btn.setMinimumWidth(140)

        self.open_btn = QPushButton("افتح مجلد العمل")
        self.open_btn.clicked.connect(self.open_workspace)
        self.open_btn.setStyleSheet(self._secondary_button_style())
        self.open_btn.setMinimumHeight(38)
        self.open_btn.setMinimumWidth(160)

        buttons.addWidget(self.run_btn)
        buttons.addWidget(self.clear_btn)
        buttons.addWidget(self.open_btn)
        buttons.addStretch(1)
        frame_layout.addLayout(buttons)

        self.status = QLabel("جاهز")
        self.status.setStyleSheet(f"color: {Theme.TEXT_SECONDARY}; background: transparent; border: none;")
        frame_layout.addWidget(self.status)

        layout.addWidget(frame)

        trace_label = QLabel("مسار التنفيذ")
        trace_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        trace_label.setStyleSheet(f"color: {Theme.TEXT_PRIMARY};")
        layout.addWidget(trace_label)

        self.trace = QTextEdit()
        self.trace.setReadOnly(True)
        self.trace.setStyleSheet(f"""
            QTextEdit {{
                background: {Theme.BG_CODE};
                color: #E2E8F0;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-family: Consolas;
            }}
        """)
        layout.addWidget(self.trace, 1)

    # ── تشغيل ────────────────────────────────────────────────────────────────
    def current_provider(self):
        manager = ProviderManager()
        name = manager.active_provider
        provider = manager.providers.get(name)
        model = manager.active_model or getattr(provider, "default_model", None)
        return name, provider, model

    def start_task(self):
        task = self.task_input.toPlainText().strip()
        if not task:
            self.append_line("error", "اكتب الطلب الأول.")
            return
        if self.worker is not None and self.worker.isRunning():
            self.append_line("error", "في مهمة شغالة بالفعل.")
            return

        name, provider, model = self.current_provider()
        if name == "ollama":
            self.append_line(
                "error",
                "الوكيل محتاج مزود بيدعم tool calling. اختار NVIDIA أو OpenRouter من تاب النماذج الأول.",
            )
            return

        self.append_line("step", f"المزود: {name} · الموديل: {model or 'الافتراضي'}")
        self.status.setText("شغال...")
        self.run_btn.setEnabled(False)

        self.worker = AgentWorker(provider, model, task, self)
        self.worker.event.connect(self.append_line)
        self.worker.confirm_needed.connect(self.ask_confirmation)
        self.worker.finished_run.connect(self.finish_task)
        self.worker.start()

    def ask_confirmation(self, name, summary):
        answer = QMessageBox.question(
            self,
            "تأكيد تنفيذ",
            f"الوكيل عايز ينفذ أداة محتاجة تأكيد:\n\n{name}\n{summary}\n\nتنفذها؟",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        self.worker.answer(answer == QMessageBox.Yes)

    def finish_task(self, result):
        self.run_btn.setEnabled(True)
        self.status.setText("خلص" if result.get("ok") else "اتوقف")
        artifacts = result.get("artifacts") or []
        if artifacts:
            self.append_line("result", "ملفات المهمة:\n" + "\n".join(artifacts))

    def append_line(self, kind, text):
        label = KIND_LABELS.get(kind, kind)
        self.trace.append(f"{label}: {text}")
        self.trace.verticalScrollBar().setValue(self.trace.verticalScrollBar().maximum())

    def clear_trace(self):
        self.trace.clear()

    def open_workspace(self):
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(agent_tools.workspace())))

    # ── ستايل ────────────────────────────────────────────────────────────────
    def _panel_style(self):
        return f"""
            QFrame {{
                background: {Theme.BG_MAIN};
                border: 1px solid {Theme.BORDER};
                border-radius: 8px;
            }}
            QLabel {{
                background: transparent;
                border: none;
            }}
        """

    def _field_style(self):
        return f"""
            QTextEdit {{
                border: 1px solid {Theme.BORDER};
                border-radius: 8px;
                padding: 8px 10px;
                background: {Theme.BG_MAIN};
                color: {Theme.TEXT_PRIMARY};
            }}
        """

    def _button_style(self):
        return f"""
            QPushButton {{
                background: {Theme.PRIMARY};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: 700;
            }}
            QPushButton:hover {{ background: {Theme.PRIMARY_DARK}; }}
            QPushButton:disabled {{ background: {Theme.BORDER_DARK}; }}
        """

    def _secondary_button_style(self):
        return f"""
            QPushButton {{
                background: {Theme.BG_CANVAS};
                color: {Theme.TEXT_PRIMARY};
                border: 1px solid {Theme.BORDER};
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: 700;
            }}
        """
