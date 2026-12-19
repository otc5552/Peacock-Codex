import os
import uuid
import html
from datetime import datetime

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton, QStatusBar, QTabWidget, QVBoxLayout, QWidget

from core.ai_worker import MultiModelWorker
from core.providers import chat_providers
from core.memory.memory import Memory
from core.tools import Tools
from ui.chat_area import ChatArea
from ui.code_editor_tab import CodeEditorTab
from ui.file_tools_tab import FileToolsTab
from ui.input_box import InputBox
from ui.agent_tab import AgentTab
from ui.assistant_tab import AssistantTab
from ui.model_providers_tab import ModelProvidersTab
from ui.sidebar import Sidebar
from ui.background import BackgroundWidget
from ui.styles import Theme


class MainWindow(QMainWindow):
    # إشارات عشان نتيجة فحص التحديثات توصل لخيط الواجهة، مش تتلمس من الخلفية
    update_available = pyqtSignal(str)
    update_checked = pyqtSignal(str)
    update_failed = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Peacock Codex V2")
        self.setMinimumSize(1100, 720)
        self.resize(1380, 860)
        self.setStyleSheet(Theme.get_stylesheet())

        self.memory = Memory()
        self.session_id = str(uuid.uuid4())[:8]
        self.thinking_bubble = None
        self.last_code = None
        self.worker = None
        self._pending_session_id = None
        self.tray_menu = None

        self._apply_branding()

        self.setup_ui()
        self._build_tray()
        self.update_available.connect(self._show_update_prompt)
        self.update_checked.connect(lambda message: self.status_bar.showMessage(message, 6000))
        self.update_failed.connect(self._show_update_error)
        self._check_updates_async()

    def _apply_branding(self):
        """أيقونة النافذة وشريط المهام من ملفات الهوية في assets/branding."""
        assets = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                              "assets", "branding")
        for name in ("peacock-codex.ico", "peacock-codex-icon-256.png", "peacock-codex-icon.png"):
            icon_path = os.path.join(assets, name)
            if os.path.isfile(icon_path):
                self.setWindowIcon(QIcon(icon_path))
                break
        if os.name == "nt":
            # ويندوز بيجمع أيقونة شريط المهام على معرّف التطبيق، مش على المسار.
            try:
                import ctypes

                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PeacockCodex.V2")
            except Exception:
                pass

    def setup_ui(self):
        central = BackgroundWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.new_chat_clicked.connect(self.new_chat)
        self.sidebar.session_selected.connect(self.switch_session)
        self.sidebar.session_delete_requested.connect(self.delete_session)
        self.sidebar.setVisible(False)

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        content_layout.addWidget(self._build_top_bar())
        content_layout.addWidget(self._build_tabs(), 1)

        self.input_box = InputBox()
        self.input_box.message_sent.connect(self.send_message)
        self.input_box.file_selected.connect(self.handle_uploaded_file)
        self.input_box.action_selected.connect(self.handle_plus_action)
        content_layout.addWidget(self.input_box)

        main_layout.addWidget(content, 1)
        main_layout.addWidget(self.sidebar)

        self.status_bar = QStatusBar()
        self.status_bar.setStyleSheet(f"""
            QStatusBar {{
                background: {Theme.BG_MAIN};
                color: {Theme.TEXT_SECONDARY};
                border-top: 1px solid {Theme.BORDER};
                padding: 3px 10px;
            }}
        """)
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("جاهز")

        provider_line, model_line = self._active_model_line()
        self.chat_area.add_message(
            "Peacock Codex V2",
            (
                "<b>\u2067مرحباً بك في \u2066Peacock Codex V2.\u2069\u2069</b><br><br>"
                "اكتب طلبك وسأتعامل معه كنظام عمل متكامل: محادثة، كتابة كود، بناء مشروع، "
                "أو تجهيز ملف للتعديل داخل محرر الأكواد.<br><br>"
                f"<b>المزود:</b> {provider_line}<br>"
                f"<b>الموديل:</b><br>\u2066{model_line}\u2069<br>"
                "<b>الأدوات:</b> ذاكرة محادثات، حفظ مشاريع، محرر كود، تشغيل سريع"
            ),
            is_user=False,
        )
        self.memory.ensure_session(self.session_id, "محادثة جديدة")
        self.refresh_sessions()

    def _active_model_line(self):
        """اسم المزود والموديل الشغال فعلاً، بدل سطر ثابت بيفضل غلط."""
        try:
            from core.providers import chat_providers

            active = chat_providers.get_active() or {}
            provider_id = str(active.get("provider") or "").strip()
            model_id = str(active.get("model") or "").strip()
            specs = chat_providers.provider_specs()
            provider_name = (specs.get(provider_id) or {}).get("name") or provider_id or "مفيش مزود متظبط"
            if not model_id:
                model_id = "مفيش موديل متختار"
            return provider_name, model_id
        except Exception:
            return "مفيش مزود متظبط", "مفيش موديل متختار"

    def _build_top_bar(self):
        top_bar = QFrame()
        top_bar.setFixedHeight(62)
        top_bar.setStyleSheet(f"""
            QFrame {{
                background: {Theme.BG_MAIN};
                border-bottom: 1px solid {Theme.BORDER};
            }}
        """)

        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(24, 0, 24, 0)
        top_layout.setSpacing(12)

        title = QLabel("Peacock Codex V2")
        title.setFont(QFont("Segoe UI", 15, QFont.Bold))
        title.setStyleSheet(f"color: {Theme.TEXT_PRIMARY}; border: none;")
        top_layout.addWidget(title)

        provider_name, _ = self._active_model_line()
        self.status_label = QLabel(f"جاهز | {provider_name}")
        self.status_label.setStyleSheet(f"""
            color: {Theme.TEXT_SECONDARY};
            background: {Theme.BG_CANVAS};
            border: 1px solid {Theme.BORDER};
            border-radius: 8px;
            padding: 6px 10px;
        """)
        top_layout.addWidget(self.status_label)
        top_layout.addStretch()

        projects_btn = QPushButton("المشاريع")
        projects_btn.setCursor(Qt.PointingHandCursor)
        projects_btn.setToolTip("فتح مجلد المشاريع المحفوظة")
        projects_btn.setStyleSheet(f"""
            QPushButton {{
                background: {Theme.BG_MAIN};
                color: {Theme.TEXT_PRIMARY};
                border: 1px solid {Theme.BORDER};
                border-radius: 8px;
                padding: 8px 14px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: {Theme.PRIMARY_LIGHT};
                border-color: {Theme.PRIMARY};
                color: {Theme.PRIMARY_DARK};
            }}
        """)
        projects_btn.clicked.connect(lambda checked=False: Tools.open_folder())
        top_layout.addWidget(projects_btn)

        self.menu_btn = QPushButton("☰")
        self.menu_btn.setCursor(Qt.PointingHandCursor)
        self.menu_btn.setToolTip("عرض المحادثات السابقة")
        self.menu_btn.setFixedSize(42, 38)
        self.menu_btn.setStyleSheet(f"""
            QPushButton {{
                background: rgba(255, 255, 255, 0.10);
                color: {Theme.TEXT_PRIMARY};
                border: 1px solid {Theme.BORDER};
                border-radius: 8px;
                font-size: 18px;
                font-weight: 800;
            }}
            QPushButton:hover {{
                background: {Theme.PRIMARY};
                color: white;
            }}
        """)
        self.menu_btn.clicked.connect(self.toggle_conversations)
        top_layout.addWidget(self.menu_btn)
        return top_bar

    def _build_tabs(self):
        self.tab_widget = QTabWidget()
        self.tab_widget.setDocumentMode(True)
        self.tab_widget.setStyleSheet(f"""
            QTabWidget::pane {{
                border: none;
                background: {Theme.BG_CANVAS};
            }}
            QTabBar {{
                background: {Theme.BG_MAIN};
            }}
            QTabBar::tab {{
                padding: 12px 22px;
                font-size: 13px;
                font-weight: 600;
                color: {Theme.TEXT_SECONDARY};
                background: transparent;
                border: none;
                border-bottom: 3px solid transparent;
            }}
            QTabBar::tab:selected {{
                color: {Theme.TEXT_PRIMARY};
                border-bottom: 3px solid {Theme.PRIMARY};
            }}
            QTabBar::tab:hover {{
                color: {Theme.PRIMARY_DARK};
                background: {Theme.BG_HOVER};
            }}
        """)

        self.chat_area = ChatArea()
        self.tab_widget.addTab(self.chat_area, "المحادثة")

        self.assistant_tab = AssistantTab()
        self.tab_widget.addTab(self.assistant_tab, "المساعد")

        self.code_editor_tab = CodeEditorTab()
        self.tab_widget.addTab(self.code_editor_tab, "محرر الأكواد")

        self.file_tools_tab = FileToolsTab()
        self.tab_widget.addTab(self.file_tools_tab, "الملفات")

        self.agent_tab = AgentTab()
        self.tab_widget.addTab(self.agent_tab, "الوكيل")

        self.model_providers_tab = ModelProvidersTab()
        self.model_providers_tab.provider_changed.connect(self.on_provider_changed)
        self.tab_widget.addTab(self.model_providers_tab, "النماذج")
        self._show_active_provider()
        return self.tab_widget

    def _build_tray(self):
        """أيقونة في شريط النظام عشان التذكيرات تفضل شغالة والنافذة مقفولة."""
        from PyQt5.QtWidgets import QMenu, QSystemTrayIcon

        if not QSystemTrayIcon.isSystemTrayAvailable():
            self.tray = None
            return
        self.tray = QSystemTrayIcon(self.windowIcon(), self)
        self.tray.setToolTip("Peacock Codex V2 — المساعد شغال")
        # مرجع محفوظ: من غيره القائمة ممكن تتجمع وتختفي من شريط النظام
        self.tray_menu = QMenu()
        menu = self.tray_menu
        show_action = menu.addAction("افتح النافذة")
        show_action.triggered.connect(self.showNormal)
        hide_action = menu.addAction("اخفي في شريط النظام")
        hide_action.triggered.connect(self.hide)
        menu.addSeparator()
        check_action = menu.addAction("فحص الأتمتة على الجهاز")
        check_action.triggered.connect(self._run_selfcheck)
        update_action = menu.addAction("التحقق من التحديثات…")
        update_action.triggered.connect(lambda: self._check_updates_async(manual=True))
        menu.addSeparator()
        quit_action = menu.addAction("خروج")
        quit_action.triggered.connect(self._quit_app)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

    def _check_updates_async(self, manual=False):
        """يسأل GitHub في الخلفية عن إصدار أحدث، ويسأل المستخدم لو فيه.

        manual=True معناها إنه طلبها من القائمة، فبنقول حتى لو مفيش تحديث.
        """
        import json
        import threading

        def worker():
            try:
                from core import updates

                info = updates.check()
            except Exception as exc:
                if manual:
                    self.update_failed.emit(f"{type(exc).__name__}: {exc}")
                return
            if info.get("error"):
                if manual:
                    self.update_failed.emit(info["error"])
                return
            try:
                updates.record_check(info)
            except Exception:
                pass
            if not info.get("update_available"):
                if manual:
                    self.update_checked.emit(f"مفيش تحديث جديد. عندك {info.get('current')} وهو الأحدث.")
                return
            if manual or updates.should_prompt(info):
                # عناصر الواجهة بتتلمس من خيط الواجهة بس
                try:
                    self.update_available.emit(json.dumps(info, ensure_ascii=False))
                except RuntimeError:
                    # النافذة اتقفلت والتحديث لسه بيتفحص
                    return
            elif manual:
                self.update_checked.emit(f"في إصدار أحدث ({info.get('latest')}).")

        threading.Thread(target=worker, name="peacock-update-check", daemon=True).start()

    def _show_update_error(self, message):
        from PyQt5.QtWidgets import QMessageBox

        QMessageBox.warning(
            self, "فحص التحديثات",
            f"معرفتش أفحص التحديثات دلوقتي.\n{message}\n\nالتطبيق شغال عادي.")

    def _show_update_prompt(self, payload):
        """يسأل المستخدم: تحدّث دلوقتي ولا لاحقًا، ويعرض الإصدار واللي اتغير."""
        import json

        from PyQt5.QtWidgets import QMessageBox

        from core import updates

        try:
            info = json.loads(payload)
        except Exception:
            return
        box = QMessageBox(self)
        box.setWindowTitle("تحديث Peacock Codex")
        box.setIcon(QMessageBox.Information)
        # أرقام الإصدارات بين علامتي عزل اتجاه (LRI…PDI) عشان كل رقم يترسم
        # بحروفه صح جوه سطر عربي، والأقواس ما تقلبش ترتيبها.
        latest = f"\u2066{info.get('latest')}\u2069"
        current = f"\u2066{info.get('current')}\u2069"
        box.setText(f"في إصدار أحدث: {latest}\nعندك دلوقتي: {current}")
        notes = (info.get("notes") or "").strip()
        if notes:
            box.setInformativeText("اللي اتغير:\n" + notes[:1200])
        else:
            box.setInformativeText("ذاكرتك وتذكيراتك وإعداداتك ومفاتيحك هتفضل زي ما هي.")
        now_button = box.addButton("حدّث الآن", QMessageBox.AcceptRole)
        later_button = box.addButton("لاحقًا", QMessageBox.RejectRole)
        box.setDefaultButton(now_button)
        box.exec_()
        if box.clickedButton() is now_button:
            self._run_update(info)
        else:
            try:
                updates.record_decline(info)
            except Exception:
                pass
            self.status_bar.showMessage(
                "تمام. مش هنسأل تاني على الإصدار ده إلا بعد يوم أو لو نزل إصدار أحدث.", 8000)

    def _run_update(self, info):
        """ينزّل المثبّت ويتأكد منه في الخلفية، وبعدين يشغّله ويقفل التطبيق."""
        import threading
        import time

        from PyQt5.QtWidgets import QApplication, QMessageBox, QProgressDialog

        from core import updates

        dialog = QProgressDialog("بننزّل التحديث…", "", 0, 100, self)
        dialog.setWindowTitle("تحديث Peacock Codex")
        dialog.setWindowModality(Qt.WindowModal)
        dialog.setCancelButton(None)
        dialog.setMinimumDuration(0)
        dialog.setValue(0)
        result = {}

        def progress(done, total):
            if total:
                result["percent"] = min(100, int(done * 100 / total))

        def worker():
            try:
                result.update(updates.update_now(info, progress=progress))
            except Exception as exc:
                result.update({"ok": False, "reason": f"{type(exc).__name__}: {exc}"})

        thread = threading.Thread(target=worker, name="peacock-update-download", daemon=True)
        thread.start()
        while thread.is_alive():
            dialog.setValue(int(result.get("percent") or 0))
            QApplication.processEvents()
            time.sleep(0.05)
        dialog.close()

        if not result.get("ok"):
            QMessageBox.warning(
                self, "التحديث ماحصلش",
                f"{result.get('reason') or 'حصل خطأ مش معروف'}\n\n"
                "التطبيق زي ما هو على الإصدار الحالي، وذاكرتك وإعداداتك مش اتأثروا.")
            return
        QMessageBox.information(
            self, "التحديث بدأ",
            f"المثبّت اتنزّل واتأكد منه ({result.get('size')} بايت).\n"
            f"التطبيق هيتقفل دلوقتي والمثبّت هيفتحه على الإصدار {result.get('version')}.\n"
            "ذاكرتك وتذكيراتك وإعداداتك ومفاتيحك في مكانها.")
        self._quit_app()

    def _running_workers(self):
        workers = []
        for worker in (getattr(self, "worker", None),
                       getattr(getattr(self, "agent_tab", None), "worker", None),
                       getattr(getattr(self, "assistant_tab", None), "worker", None)):
            if worker is not None and worker.isRunning():
                workers.append(worker)
        return workers

    def _confirm_quit_with_workers(self):
        workers = self._running_workers()
        if not workers:
            return True
        from PyQt5.QtWidgets import QMessageBox

        answer = QMessageBox.question(
            self, "في شغل شغال",
            "في مهمة لسه شغالة. الخروج دلوقتي ممكن يقطعها. تخرج برضه؟",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if answer != QMessageBox.Yes:
            return False
        for worker in workers:
            worker.wait(3000)
        return True

    def _run_selfcheck(self):
        """يفحص الشاشة والماوس والكيبورد والنوافذ وPowerShell وشريط النظام ويوري النتيجة."""
        from PyQt5.QtWidgets import QMessageBox

        from core.automation import selfcheck

        results = selfcheck.run()
        lines = selfcheck.report_lines(results)
        passed = sum(1 for item in results if item["ok"])
        box = QMessageBox(self)
        box.setWindowTitle("فحص الأتمتة")
        box.setIcon(QMessageBox.Information if passed == len(results) else QMessageBox.Warning)
        box.setText(f"{passed}/{len(results)} شغال على الجهاز ده")
        box.setDetailedText("\n".join(lines))
        box.exec_()

    def _on_tray_activated(self, reason):
        from PyQt5.QtWidgets import QSystemTrayIcon

        if reason == QSystemTrayIcon.Trigger:
            self.showNormal()
            self.raise_()

    def _quit_app(self):
        if not self._confirm_quit_with_workers():
            return
        try:
            if getattr(self, "assistant_tab", None) and self.assistant_tab.assistant:
                self.assistant_tab.assistant.stop_scheduler()
        finally:
            from PyQt5.QtWidgets import QApplication

            QApplication.quit()

    def closeEvent(self, event):
        """الإغلاق بيخفيه في شريط النظام بدل ما يقتل التذكيرات."""
        if getattr(self, "tray", None):
            event.ignore()
            self.hide()
            self.tray.showMessage("Peacock Codex V2", "شغال في شريط النظام، والتذكيرات لسه بتشتغل.",
                                  self.windowIcon(), 4000)
            return
        if not self._confirm_quit_with_workers():
            event.ignore()
            return
        super().closeEvent(event)

    def _show_active_provider(self):
        active = chat_providers.get_active()
        provider = active.get("provider") or chat_providers.DEFAULT_ACTIVE["provider"]
        model = active.get("model")
        self.status_label.setText(f"جاهز | {provider} · {model}" if model else f"جاهز | {provider}")

    def on_provider_changed(self, label):
        self.status_label.setText(f"جاهز | {label}")

    def send_message(self, text):
        if self.input_box.is_processing:
            return

        self._pending_session_id = self.session_id
        self.chat_area.add_message("أنت", text, is_user=True)
        self.memory.save_message(self.session_id, "user", text)
        self.sidebar.update_session_name(self.session_id, text[:34] or "محادثة")
        self.refresh_sessions()

        self.input_box.set_processing(True)
        self.status_label.setText("جاري التفكير...")
        self.status_bar.showMessage("جاري إرسال الطلب إلى النموذج المحلي")
        self.thinking_bubble = self.chat_area.add_thinking()

        build_keywords = [
            "ابني", "بناء", "برمج", "كود", "لعبة", "موقع", "تطبيق", "برنامج",
            "اكتب كود", "صمم", "أنشئ", "اعمل", "build", "code", "app", "website",
            "اصنع", "كودكس",
        ]
        is_build = any(word in text.lower() for word in build_keywords)

        history = self.memory.get_conversation_history(self.session_id, limit=30)
        self.worker = MultiModelWorker(text, is_build_request=is_build, history=history)
        self.worker.response_signal.connect(self.handle_response)
        self.worker.progress_signal.connect(self.update_status)
        self.worker.start()

    def update_status(self, message):
        self.status_bar.showMessage(message)

    def handle_response(self, response_type, content):
        # الرد بيتحفظ في المحادثة اللي اتبعت منها، حتى لو المستخدم بدّل أثناء التفكير
        origin_session = self._pending_session_id or self.session_id
        self._pending_session_id = None
        still_current = origin_session == self.session_id
        if self.thinking_bubble:
            self.chat_area.remove_thinking(self.thinking_bubble)
            self.thinking_bubble = None

        if response_type == "code":
            self.last_code = content
            path = Tools.save_project(content, "project")
            if still_current:
                self.chat_area.add_message(
                    "Peacock Codex V2",
                    (
                        "<b>تم بناء المشروع وحفظه.</b><br><br>"
                        f"<b>المسار:</b> <code>{path}</code><br><br>"
                        "تم تحميل الكود تلقائياً في محرر الأكواد حتى تراجعه أو تشغله."
                    ),
                    is_user=False,
                )
            if still_current:
                self.code_editor_tab.set_code(content)
            self.memory.save_project(f"مشروع {datetime.now().strftime('%H:%M')}", {"path": path})
        elif response_type == "error":
            if still_current:
                self.chat_area.add_message("خطأ", content, is_user=False)
        else:
            if still_current:
                self.chat_area.add_message("Peacock Codex V2", content, is_user=False)

        self.memory.save_message(origin_session, "assistant", content)
        self.refresh_sessions()
        self.input_box.set_processing(False)
        self._show_active_provider()
        self.status_bar.showMessage("جاهز" if still_current else "وصل الرد في المحادثة اللي بعت منها")

    def handle_uploaded_file(self, path):
        if path.lower().endswith(".zip"):
            result = Tools.extract(path)
            if result.get("success"):
                self.chat_area.add_message(
                    "Peacock Codex V2",
                    f"تم فك ضغط الملف: <code>{result.get('path')}</code>",
                    is_user=False,
                )
            else:
                self.chat_area.add_message("خطأ", result.get("error", "تعذر فك الضغط"), is_user=False)
            return

        result = Tools.read_file(path)
        if not result.get("success"):
            self.chat_area.add_message("خطأ", result.get("error", "تعذر قراءة الملف"), is_user=False)
            return

        content = result.get("content", "")
        name = os.path.basename(path)
        preview = html.escape(content[:1200] + ("..." if len(content) > 1200 else ""))
        self.chat_area.add_message(
            "Peacock Codex V2",
            f"تم رفع وقراءة الملف <b>{name}</b>.<br><br><code>{preview}</code>",
            is_user=False,
        )
        self.code_editor_tab.set_code(content)
        self.tab_widget.setCurrentWidget(self.code_editor_tab)

    def handle_plus_action(self, action_id):
        if action_id == "camera":
            try:
                os.startfile("microsoft.windows.camera:")
                self.chat_area.add_message(
                    "Peacock Codex V2",
                    "تم فتح تطبيق الكاميرا. بعد التقاط الصورة ارفعها من زر + ليقرأها التطبيق.",
                    is_user=False,
                )
            except Exception as exc:
                self.chat_area.add_message(
                    "Peacock Codex V2",
                    f"تعذر فتح الكاميرا تلقائياً: {exc}",
                    is_user=False,
                )
            return

        if action_id == "document":
            self.tab_widget.setCurrentWidget(self.file_tools_tab)
            self.status_bar.showMessage("اختر نوع الملف من تبويب الملفات")
            return

        hints = {
            "image": "اكتب وصف الصورة ثم اضغط إرسال. يمكن ضبط نموذج الصور من ملف data/model_providers.json أو API /media/providers.",
            "video": "اكتب وصف الفيديو ثم اضغط إرسال. أضف مزود فيديو محلي أو API قبل التوليد.",
            "search": "اكتب موضوع البحث وسيجلب التطبيق نتائج تفصيلية من الانترنت.",
            "deep_thinking": "وضع التفكير العميق يستخدم سياق المحادثة كاملة ويطلب تحليلاً أكثر عمقاً من النموذج.",
            "codex": "وضع كودكس يوجه الطلب لصناعة أو تعديل كود ومشاريع حقيقية قابلة للحفظ.",
        }
        if action_id in hints:
            self.status_bar.showMessage(hints[action_id])

    def open_in_editor(self):
        if self.last_code:
            self.code_editor_tab.set_code(self.last_code)
            self.tab_widget.setCurrentWidget(self.code_editor_tab)

    def new_chat(self):
        self.session_id = str(uuid.uuid4())[:8]
        self.memory.ensure_session(self.session_id, "محادثة جديدة")
        self.chat_area.remove_all_messages()
        self.chat_area.add_message(
            "Peacock Codex V2",
            "محادثة جديدة جاهزة. اكتب طلبك وسأبدأ من هنا.",
            is_user=False,
        )
        self.sidebar.add_session(self.session_id, "محادثة جديدة")
        self.refresh_sessions()
        self.status_bar.showMessage(f"محادثة جديدة | {self.session_id}")

    def switch_session(self, session_id):
        self.session_id = session_id
        self.chat_area.remove_all_messages()
        history = self.memory.get_conversation_history(session_id)
        if history:
            for msg in history[-20:]:
                is_user = msg["role"] == "user"
                sender = "أنت" if is_user else "Peacock Codex V2"
                self.chat_area.add_message(sender, msg["content"], is_user=is_user)
        else:
            self.chat_area.add_message(
                "Peacock Codex V2",
                "لا توجد رسائل محفوظة لهذه المحادثة بعد.",
                is_user=False,
            )
        self.sidebar.setVisible(False)
        self.status_bar.showMessage(f"تم تحميل المحادثة | {session_id}")

    def toggle_conversations(self):
        self.refresh_sessions()
        self.sidebar.setVisible(not self.sidebar.isVisible())

    def refresh_sessions(self):
        self.sidebar.set_sessions(self.memory.list_sessions())

    def delete_session(self, session_id):
        deleted = self.memory.delete_session(session_id)
        if not deleted:
            return
        self.sidebar.remove_session(session_id)
        if session_id == self.session_id:
            self.new_chat()
        else:
            self.refresh_sessions()
        self.status_bar.showMessage("تم حذف المحادثة")
