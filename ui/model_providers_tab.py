from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTextEdit, QVBoxLayout, QWidget

from core.media import ModelProviderRegistry
from core.providers import chat_providers
from core.providers.provider_manager import ProviderManager
from ui.styles import Theme


class ModelProvidersTab(QWidget):
    provider_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.manager = ProviderManager()
        self.setup_ui()
        self.refresh()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {Theme.BG_CANVAS};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        self._build_chat_section(layout)

        title = QLabel("إضافة نماذج الصور والفيديو")
        title.setFont(QFont("Segoe UI", 15, QFont.Bold))
        title.setStyleSheet(f"color: {Theme.TEXT_PRIMARY};")
        layout.addWidget(title)

        form = QFrame()
        form.setStyleSheet(f"""
            QFrame {{
                background: {Theme.BG_MAIN};
                border: 1px solid {Theme.BORDER};
                border-radius: 8px;
            }}
        """)
        grid = QGridLayout(form)
        grid.setContentsMargins(14, 14, 14, 14)
        grid.setSpacing(10)

        self.media_type = QComboBox()
        self.media_type.addItems(["image", "video"])
        self.provider_id = QLineEdit()
        self.provider_id.setPlaceholderText("provider_id مثال: local_comfyui")
        self.name = QLineEdit()
        self.name.setPlaceholderText("اسم النموذج")
        self.endpoint = QLineEdit()
        self.endpoint.setPlaceholderText("API endpoint")
        self.auth_env = QLineEdit()
        self.auth_env.setPlaceholderText("اسم متغير البيئة لمفتاح API اختياري")
        self.response_format = QComboBox()
        self.response_format.addItems(["automatic1111", "url_or_base64"])

        fields = [
            ("النوع", self.media_type),
            ("المعرف", self.provider_id),
            ("الاسم", self.name),
            ("الرابط", self.endpoint),
            ("API Env", self.auth_env),
            ("صيغة الرد", self.response_format),
        ]
        for row, (label, widget) in enumerate(fields):
            grid.addWidget(QLabel(label), row, 0)
            grid.addWidget(widget, row, 1)
            widget.setStyleSheet(self._field_style())

        save_btn = QPushButton("حفظ النموذج")
        save_btn.clicked.connect(self.save_provider)
        save_btn.setStyleSheet(self._button_style())
        grid.addWidget(save_btn, len(fields), 1)
        layout.addWidget(form)

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setStyleSheet(f"""
            QTextEdit {{
                background: {Theme.BG_CODE};
                color: #E2E8F0;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-family: Consolas;
            }}
        """)
        layout.addWidget(self.output, 1)

    # ── نماذج المحادثة ───────────────────────────────────────────────────────
    def _build_chat_section(self, layout):
        title = QLabel("نماذج المحادثة")
        title.setFont(QFont("Segoe UI", 15, QFont.Bold))
        title.setStyleSheet(f"color: {Theme.TEXT_PRIMARY};")
        layout.addWidget(title)

        hint = QLabel("Ollama محلي، أو أي مزود متوافق مع OpenAI (NVIDIA NIM، OpenRouter، OpenCode).")
        hint.setStyleSheet(f"color: {Theme.TEXT_SECONDARY};")
        layout.addWidget(hint)

        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background: {Theme.BG_MAIN};
                border: 1px solid {Theme.BORDER};
                border-radius: 8px;
            }}
        """)
        grid = QGridLayout(frame)
        grid.setContentsMargins(14, 14, 14, 14)
        grid.setSpacing(10)
        grid.setColumnMinimumWidth(0, 90)

        self.chat_provider = QComboBox()
        self.chat_provider.addItems(self.manager.names())
        self.chat_provider.setStyleSheet(self._field_style())
        self.chat_provider.currentTextChanged.connect(self._on_provider_selected)

        self.chat_model = QComboBox()
        self.chat_model.setStyleSheet(self._field_style())

        self.chat_model_custom = QLineEdit()
        self.chat_model_custom.setPlaceholderText("موديل مخصص (اختياري): اكتب معرف الموديل لو مش في القائمة")
        self.chat_model_custom.setStyleSheet(self._field_style())

        self.chat_key_status = QLabel("")
        self.chat_key_status.setStyleSheet(f"color: {Theme.TEXT_SECONDARY}; border: none;")

        provider_label = QLabel("المزود")
        provider_label.setMinimumWidth(90)
        grid.addWidget(provider_label, 0, 0)
        grid.addWidget(self.chat_provider, 0, 1)
        model_label = QLabel("الموديل")
        model_label.setMinimumWidth(90)
        grid.addWidget(model_label, 1, 0)
        grid.addWidget(self.chat_model, 1, 1)
        grid.addWidget(self.chat_model_custom, 2, 1)
        key_label = QLabel("المفتاح")
        key_label.setMinimumWidth(90)
        grid.addWidget(key_label, 3, 0)
        grid.addWidget(self.chat_key_status, 3, 1)

        buttons = QHBoxLayout()
        fetch_btn = QPushButton("جلب النماذج")
        fetch_btn.clicked.connect(self.fetch_models)
        fetch_btn.setStyleSheet(self._button_style())
        test_btn = QPushButton("اختبار")
        test_btn.clicked.connect(self.test_provider)
        test_btn.setStyleSheet(self._secondary_button_style())
        use_btn = QPushButton("استخدم النموذج ده")
        use_btn.clicked.connect(self.use_provider)
        use_btn.setStyleSheet(self._button_style())
        for button in (fetch_btn, test_btn, use_btn):
            button.setMinimumHeight(38)
        buttons.addWidget(fetch_btn)
        buttons.addWidget(test_btn)
        buttons.addWidget(use_btn)
        buttons.addStretch(1)
        grid.addLayout(buttons, 4, 1)

        layout.addWidget(frame)

        active = chat_providers.get_active()
        index = self.chat_provider.findText(active.get("provider") or "ollama")
        if index >= 0:
            self.chat_provider.setCurrentIndex(index)
        self._on_provider_selected(self.chat_provider.currentText())
        if active.get("model"):
            self.chat_model.setCurrentText(active["model"])

    def _on_provider_selected(self, provider_name):
        spec = chat_providers.provider_specs().get(provider_name) or {}
        models = spec.get("models") or (["qwen2.5-coder:14b"] if provider_name == "ollama" else [])
        self.chat_model.clear()
        self.chat_model.addItems(models)
        if models:
            self.chat_model.setCurrentText(models[0])

        configured, env_name = chat_providers.key_status(provider_name)
        if env_name is None:
            self.chat_key_status.setText("Ollama محلي، مفيش مفتاح مطلوب")
        elif configured:
            self.chat_key_status.setText(f"متظبط من {env_name}")
        else:
            self.chat_key_status.setText(f"مش متظبط: حط المفتاح في {env_name}")

    def fetch_models(self):
        provider_name = self.chat_provider.currentText()
        self.output.append(f"جاري جلب نماذج {provider_name}...")
        models = self.manager.models(provider_name)
        if not models:
            self.output.append("مفيش نماذج رجعت من المزود.")
            return
        chat_providers.save_models(provider_name, models)
        current = self.chat_model.currentText()
        self.chat_model.clear()
        self.chat_model.addItems(models)
        if current in models:
            self.chat_model.setCurrentText(current)
        self.output.append(f"{len(models)} موديل متاح لـ {provider_name}.")

    def selected_model(self):
        return self.chat_model_custom.text().strip() or self.chat_model.currentText().strip() or None

    def test_provider(self):
        provider_name = self.chat_provider.currentText()
        model = self.selected_model()
        provider = self.manager.providers.get(provider_name)
        if provider is None:
            self.output.append("المزود مش موجود.")
            return
        self.output.append(f"اختبار {provider_name} / {model or 'الموديل الافتراضي'}...")
        if provider_name == "ollama":
            result = provider.generate("قول تمام بس", model or self.manager.ollama_model)
        else:
            result = provider.generate("قول تمام بس", model, timeout=90)
        self.output.append(f"النتيجة:\n{result[:600]}")

    def use_provider(self):
        provider_name = self.chat_provider.currentText()
        model = self.selected_model()
        if not self.manager.set_provider(provider_name, model):
            self.output.append("مش قادر أختار المزود ده.")
            return
        label = f"{provider_name} · {model}" if model else provider_name
        self.output.append(f"تم اختيار: {label}")
        self.provider_changed.emit(label)

    # ── نماذج الصور والفيديو ────────────────────────────────────────────────
    def save_provider(self):
        provider_id = self.provider_id.text().strip()
        endpoint = self.endpoint.text().strip()
        if not provider_id or not endpoint:
            self.output.append("اكتب معرف النموذج والرابط أولاً.")
            return

        headers = {}
        if self.auth_env.text().strip():
            headers["Authorization"] = f"Bearer env:{self.auth_env.text().strip()}"

        media_type = self.media_type.currentText()
        template = {"prompt": "{{prompt}}"}
        if media_type == "image":
            template.update({"width": "{{width}}", "height": "{{height}}", "steps": "{{steps}}"})
        else:
            template.update({"seconds": "{{seconds}}"})

        result = ModelProviderRegistry.add_provider(
            media_type,
            provider_id,
            {
                "name": self.name.text().strip() or provider_id,
                "endpoint": endpoint,
                "method": "POST",
                "headers": headers,
                "payload_template": template,
                "response_format": self.response_format.currentText(),
            },
        )
        self.output.append(result.get("message", "تم الحفظ"))
        self.refresh()

    def refresh(self):
        self.output.clear()
        active = chat_providers.get_active()
        self.output.append(f"المزود النشط: {active.get('provider')} · {active.get('model') or 'الموديل الافتراضي'}")
        providers = ModelProviderRegistry.list_providers()
        for media_type, group in providers.items():
            self.output.append(f"[{media_type}] default={group.get('default')}")
            for provider_id, provider in group.get("providers", {}).items():
                self.output.append(f"  - {provider_id}: {provider.get('name')} -> {provider.get('endpoint')}")

    def _field_style(self):
        return f"""
            QLineEdit, QComboBox {{
                border: 1px solid {Theme.BORDER};
                border-radius: 8px;
                padding: 8px 10px;
                background: {Theme.BG_MAIN};
                color: {Theme.TEXT_PRIMARY};
            }}
            QComboBox QLineEdit {{
                background: transparent;
                border: none;
                padding: 0;
                color: {Theme.TEXT_PRIMARY};
            }}
            QComboBox QAbstractItemView {{
                background: {Theme.BG_MAIN};
                color: {Theme.TEXT_PRIMARY};
                selection-background-color: {Theme.PRIMARY};
                selection-color: white;
            }}
        """

    def _button_style(self):
        return f"""
            QPushButton {{
                background: {Theme.PRIMARY};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 14px;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background: {Theme.PRIMARY_DARK};
            }}
        """

    def _secondary_button_style(self):
        return f"""
            QPushButton {{
                background: {Theme.BG_CANVAS};
                color: {Theme.TEXT_PRIMARY};
                border: 1px solid {Theme.BORDER};
                border-radius: 8px;
                padding: 10px 14px;
                font-weight: 700;
            }}
        """
