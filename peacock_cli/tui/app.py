"""واجهة التيرمنال الكاملة: اللوجو، اللوحات الخمسة، ومحادثة بنفس بيانات التطبيق."""
import time
from datetime import datetime

from . import arabic
from .cells import new_frame, put, put_text
from .logo import render_logo
from .render import Renderer
from .terminal import Terminal

BG = (1, 10, 27)
PANEL = (5, 16, 34)
BORDER = (0, 140, 165)
BORDER_DIM = (0, 68, 88)
ACCENT = (240, 196, 96)
TEXT = (214, 226, 240)
MUTED = (116, 138, 164)
USER = (86, 220, 200)
BOT = (240, 196, 96)
DANGER = (255, 120, 120)
OK = (110, 220, 150)
ACTIVE_BG = (0, 84, 104)

PANES = ("chat", "assistant", "agent", "files", "models")
PANE_TITLES = {
    "chat": "المحادثة",
    "assistant": "المساعد",
    "agent": "الوكيل",
    "files": "الملفات",
    "models": "الموديلات",
}
PANE_HINTS = {
    "chat": "اكتب رسالتك و Enter للإرسال • Esc للخروج من الكتابة",
    "assistant": "اكتب سؤال والمساعد بيرد بذاكرته • Esc للخروج",
    "agent": "اكتب مهمة و Enter لتشغيل الوكيل • الأوامر الخطرة بتترفض",
    "files": "↑↓ للتنقل • Enter للمعاينة",
    "models": "المزود النشط معلّم بـ ● • التبديل من التطبيق أو peacock config",
}


def trim_visual(text, width):
    """قص نص بصري لعرض خلايا، مع علامة قطع."""
    if width <= 0:
        return ""
    if arabic.display_width(text) <= width:
        return text
    out = ""
    for char in text:
        if arabic.display_width(out + char) > width - 1:
            break
        out += char
    return out + "…"


def write_text(frame, x, y, width, text, fg=None, bg=None, bold=False, dim=False, align="left"):
    """كتابة سطر نص (بيتشكّل ويتظبط بصريًا) في مساحة عرضها width خلية."""
    if width <= 0:
        return
    visible = trim_visual(arabic.visual(str(text)), width)
    used = arabic.display_width(visible)
    if align == "right":
        x = x + width - used
    elif align == "center":
        x = x + max(0, (width - used) // 2)
    put_text(frame, x, y, visible, fg, bg, bold, dim, limit=x + used)


def box(frame, x, y, width, height, fg=BORDER, bg=BG, title=None, title_fg=ACCENT):
    """إطار بخطوط صناديق."""
    if width < 4 or height < 2:
        return
    right = x + width - 1
    bottom = y + height - 1
    put(frame, x, y, "╭", fg, bg)
    put(frame, right, y, "╮", fg, bg)
    put(frame, x, bottom, "╰", fg, bg)
    put(frame, right, bottom, "╯", fg, bg)
    for col in range(x + 1, right):
        put(frame, col, y, "─", fg, bg)
        put(frame, col, bottom, "─", fg, bg)
    for row in range(y + 1, bottom):
        put(frame, x, row, "│", fg, bg)
        put(frame, right, row, "│", fg, bg)
        for col in range(x + 1, right):
            if frame[row][col].char == " ":
                put(frame, col, row, " ", None, bg)
    if title:
        write_text(frame, x + 2, y, width - 4, " " + title + " ", title_fg, bg, bold=True)


class PeacockUI:
    """حالة الواجهة: اللوحة الحالية، المحادثة، والمدخلات."""

    def __init__(self, terminal=None, version="2.0.0", show_logo=True):
        self.terminal = terminal
        self.version = version
        self.show_logo = show_logo
        self.pane = 0
        self.messages = []
        self.input = ""
        self.cursor = 0
        self.typing = True
        self.agent_log = []
        self.files = []
        self.file_index = 0
        self.file_preview = []
        self.facts = []
        self.reminders = []
        self.providers = []
        self.provider_id = None
        self.model = None
        self.status = ""
        self.status_until = 0.0
        self.busy = False
        self.help = False
        self.quit = False
        self._assistant = None
        self._provider = None
        self._logo_cache = {}
        self.load()

    def load(self):
        """قراءة المزود والملفات والذاكرة والتذكيرات من نفس بيانات التطبيق."""
        try:
            from core.providers import chat_providers

            active = chat_providers.get_active() or {}
            self.provider_id = active.get("provider")
            self.model = active.get("model")
            specs = chat_providers.provider_specs() or {}
            rows = []
            for key, spec in specs.items():
                rows.append({
                    "id": key,
                    "name": spec.get("name", key),
                    "models": spec.get("models") or [],
                    "configured": bool(chat_providers.key_status(key)),
                })
            self.providers = rows
        except Exception as exc:
            self.providers = []
            self.set_status(f"إعداد المزودين مش متاح: {type(exc).__name__}")
        self.refresh_files()
        self.refresh_memory()

    def refresh_files(self):
        try:
            from core.agent import tools as agent_tools

            root = agent_tools.workspace()
            items = []
            for path in sorted(root.iterdir()):
                try:
                    size = 0 if path.is_dir() else path.stat().st_size
                except OSError:
                    size = 0
                items.append({"name": path.name, "dir": path.is_dir(), "size": size, "path": path})
            self.files = items
            self.file_index = min(self.file_index, max(0, len(items) - 1))
        except Exception:
            self.files = []

    def refresh_memory(self):
        try:
            from core.assistant import Memory, Reminders

            self.facts = Memory().all(limit=40)
            self.reminders = Reminders().pending()
        except Exception:
            self.facts = []
            self.reminders = []

    def provider(self):
        if self._provider is None:
            from ..runtime import provider

            self._provider = provider()
        return self._provider

    def assistant(self):
        if self._assistant is None:
            from ..runtime import assistant

            self._assistant = assistant()
        return self._assistant

    def set_status(self, message, seconds=6.0):
        self.status = message
        self.status_until = time.time() + seconds

    # ── الرسم ──────────────────────────────────────────────────────────────
    def logo_cells(self, width, height, level):
        key = (width, height, level)
        if key not in self._logo_cache:
            self._logo_cache[key] = render_logo(width, height, level)
        return self._logo_cache[key]

    def frame(self, cols, rows, level="truecolor"):
        frame = new_frame(cols, rows, BG)
        if cols >= 96 and rows >= 24 and self.show_logo:
            self._frame_full(frame, cols, rows, level)
        elif cols >= 64 and rows >= 16:
            self._frame_compact(frame, cols, rows)
        else:
            self._frame_tiny(frame, cols, rows)
        if self.help:
            self._draw_help(frame, cols, rows)
        return frame

    def _frame_full(self, frame, cols, rows, level):
        sidebar = min(38, max(30, cols // 4))
        box(frame, 0, 0, cols, rows, BORDER, BG)
        put(frame, sidebar, 0, "┬", BORDER, BG)
        put(frame, sidebar, rows - 1, "┴", BORDER, BG)
        for row in range(1, rows - 1):
            put(frame, sidebar, row, "│", BORDER_DIM, BG)

        logo_w = sidebar - 2
        logo_h = max(6, min(18, rows - 12))
        cells = self.logo_cells(logo_w, logo_h, level)
        if cells:
            for y, line in enumerate(cells):
                for x, cell in enumerate(line):
                    put(frame, 1 + x, 1 + y, cell.char, cell.fg, cell.bg)
        top = 1 + (logo_h if cells else 0)

        write_text(frame, 2, top, sidebar - 4, "Peacock Codex V2", ACCENT, BG, bold=True, align="center")
        write_text(frame, 2, top + 1, sidebar - 4, f"الإصدار {self.version}", MUTED, BG, align="center")

        tab_top = top + 3
        for index, key in enumerate(PANES):
            y = tab_top + index
            if y >= rows - 3:
                break
            active = index == self.pane
            marker = "▸" if active else " "
            fg = ACCENT if active else TEXT
            bg = ACTIVE_BG if active else BG
            for col in range(1, sidebar):
                put(frame, col, y, " ", None, bg)
            write_text(frame, 1, y, sidebar - 2, f" {marker} {PANE_TITLES[key]} ", fg, bg, bold=active)

        write_text(frame, 2, rows - 3, sidebar - 4, "Tab للتنقل • ? مساعدة • q خروج", MUTED, BG,
                   dim=True, align="center")
        self._draw_content(frame, sidebar + 2, 1, cols - sidebar - 3, rows - 4)
        self._draw_status(frame, 1, rows - 2, cols - 2)

    def _frame_compact(self, frame, cols, rows):
        box(frame, 0, 0, cols, rows, BORDER, BG)
        write_text(frame, 2, 1, cols - 4, f"Peacock Codex V2 {self.version} — {PANE_TITLES[PANES[self.pane]]}",
                   ACCENT, BG, bold=True)
        write_text(frame, 2, 1, cols - 4, self.model or "بدون موديل", MUTED, BG, align="right")
        tabs = "  ".join(f"{index + 1}·{PANE_TITLES[key]}" for index, key in enumerate(PANES))
        write_text(frame, 2, 2, cols - 4, tabs, TEXT, BG)
        for col in range(1, cols - 1):
            put(frame, col, 3, "─", BORDER_DIM, BG)
        self._draw_content(frame, 2, 4, cols - 4, rows - 6)
        self._draw_status(frame, 1, rows - 2, cols - 2)

    def _frame_tiny(self, frame, cols, rows):
        self._draw_content(frame, 0, 0, cols, rows - 1)
        self._draw_status(frame, 0, rows - 1, cols)

    def _draw_status(self, frame, x, y, width):
        for col in range(x, x + width):
            put(frame, col, y, " ", None, PANEL)
        dot = "●" if self.provider_id else "○"
        left = f"{dot} {self.model or 'بدون موديل'}"
        right = f"Peacock Codex V2 {self.version} • {datetime.now():%H:%M}"
        if self.status and time.time() < self.status_until:
            right = self.status
        put_text(frame, x + 1, y, left, USER if self.provider_id else MUTED, PANEL, bold=True,
                 limit=x + max(10, width // 2))
        write_text(frame, x, y, width - 1, right, MUTED, PANEL, align="right", dim=True)

    def _draw_content(self, frame, x, y, width, height):
        if width < 8 or height < 3:
            return
        box(frame, x, y, width, height, BORDER, BG, title=PANE_TITLES[PANES[self.pane]])
        inner_x, inner_y = x + 2, y + 1
        inner_w, inner_h = width - 4, height - 2
        pane = PANES[self.pane]
        if pane == "chat":
            self._draw_chat(frame, inner_x, inner_y, inner_w, inner_h)
        elif pane == "assistant":
            self._draw_assistant(frame, inner_x, inner_y, inner_w, inner_h)
        elif pane == "agent":
            self._draw_agent(frame, inner_x, inner_y, inner_w, inner_h)
        elif pane == "files":
            self._draw_files(frame, inner_x, inner_y, inner_w, inner_h)
        else:
            self._draw_models(frame, inner_x, inner_y, inner_w, inner_h)

    # ── اللوحات ────────────────────────────────────────────────────────────
    def _chat_rows(self, width):
        rows = []
        for message in self.messages:
            role = message["role"]
            label = {"user": "أنت", "assistant": "بيكوك"}.get(role, "نظام")
            color = {"user": USER, "assistant": BOT}.get(role, DANGER)
            for index, logical in enumerate(arabic.wrap_logical(message["text"], max(8, width - 10))):
                rows.append((label if index == 0 else "", logical, color, role))
        return rows

    def _draw_chat(self, frame, x, y, width, height):
        body_h = max(1, height - 3)
        rows = self._chat_rows(width)
        visible = rows[-body_h:]
        offset = body_h - len(visible)
        for index, (label, logical, color, role) in enumerate(visible):
            row = y + offset + index
            rtl = arabic.is_rtl(logical)
            label_vis = arabic.visual(label) + ":" if label else ""
            label_w = arabic.display_width(label_vis) + 1 if label_vis else 0
            text_w = max(4, width - label_w)
            if label:
                if rtl:
                    write_text(frame, x + width - label_w, row, label_w, label_vis, color, BG, bold=True)
                else:
                    write_text(frame, x, row, label_w, label_vis, color, BG, bold=True)
            align = "right" if rtl else "left"
            if rtl:
                write_text(frame, x, row, text_w, logical, TEXT, BG, align="right")
            else:
                write_text(frame, x + label_w, row, text_w, logical, TEXT, BG, align="left")
        if not self.messages:
            write_text(frame, x, y, width, "ابدأ محادثة — اكتب تحت واضغط Enter.", MUTED, BG, dim=True, align="center")

        hint_y = y + height - 2
        for col in range(x, x + width):
            put(frame, col, hint_y, " ", None, PANEL)
        write_text(frame, x, hint_y, width, PANE_HINTS["chat"], MUTED, PANEL, dim=True, align="right")
        input_y = y + height - 1
        for col in range(x, x + width):
            put(frame, col, input_y, " ", None, PANEL)
        put_text(frame, x, input_y, "❯", ACCENT, PANEL, bold=True)
        field_x = x + 2
        field_w = width - 2
        if self.busy:
            write_text(frame, field_x, input_y, field_w, "… جارٍ الرد", ACCENT, PANEL, dim=True)
            return
        if not self.input and not self.typing:
            write_text(frame, field_x, input_y, field_w, "اضغط Enter للكتابة…", MUTED, PANEL, dim=True)
            return
        if not self.input:
            write_text(frame, field_x, input_y, field_w, "اكتب رسالتك هنا…", MUTED, PANEL, dim=True, align="right")
            put(frame, field_x + field_w - 1, input_y, " ", None, ACCENT, reverse=True)
            return
        visible_text = trim_visual(arabic.visual(self.input), field_w - 1)
        used = arabic.display_width(visible_text)
        rtl = arabic.is_rtl(self.input)
        align_x = field_x + field_w - used - 1 if rtl else field_x
        put_text(frame, align_x, input_y, visible_text, TEXT, PANEL, limit=field_x + field_w)
        if self.typing:
            caret = arabic.display_width(arabic.visual(self.input[: self.cursor]))
            caret_x = align_x + used - caret if rtl else align_x + caret
            put(frame, min(caret_x, field_x + field_w - 1), input_y, " ", None, ACCENT, reverse=True)

    def _draw_assistant(self, frame, x, y, width, height):
        list_w = max(18, width // 2 - 1)
        right_x = x + list_w + 2
        right_w = max(8, width - list_w - 2)
        for row in range(y, y + height - 2):
            put(frame, x + list_w + 1, row, "│", BORDER_DIM, BG)
        write_text(frame, x, y, list_w, f"ذاكرة المساعد ({len(self.facts)})", ACCENT, BG, bold=True, align="right")
        row = y + 1
        for fact in self.facts:
            if row >= y + height - 3:
                break
            write_text(frame, x, row, list_w, f"• {fact.get('body', '')[:70]}", TEXT, BG, align="right")
            row += 1
        if not self.facts:
            write_text(frame, x, y + 1, list_w, "مفيش حاجة محفوظة لسه", MUTED, BG, dim=True, align="right")

        write_text(frame, right_x, y, right_w, f"تذكيرات ({len(self.reminders)})", ACCENT, BG, bold=True)
        row = y + 1
        for reminder in self.reminders:
            if row >= y + height - 3:
                break
            due = datetime.fromtimestamp(reminder.get("due_at", 0)).strftime("%m-%d %H:%M")
            write_text(frame, right_x, row, right_w, f"{reminder.get('text', '')[:40]} — {due}", TEXT, BG,
                       align="right" if arabic.is_rtl(reminder.get("text", "")) else "left")
            row += 1
        if not self.reminders:
            write_text(frame, right_x, y + 1, right_w, "مفيش تذكيرات", MUTED, BG, dim=True, align="right")

        hint_y = y + height - 2
        for col in range(x, x + width):
            put(frame, col, hint_y, " ", None, PANEL)
        write_text(frame, x, hint_y, width, PANE_HINTS["assistant"], MUTED, PANEL, dim=True, align="right")
        input_y = y + height - 1
        for col in range(x, x + width):
            put(frame, col, input_y, " ", None, PANEL)
        put_text(frame, x, input_y, "❯", ACCENT, PANEL, bold=True)
        if self.busy:
            write_text(frame, x + 2, input_y, width - 2, "… جارٍ الرد", ACCENT, PANEL, dim=True)
        elif self.input:
            write_text(frame, x + 2, input_y, width - 2, self.input, TEXT, PANEL,
                       align="right" if arabic.is_rtl(self.input) else "left")
        else:
            write_text(frame, x + 2, input_y, width - 2, "اسأل المساعد…", MUTED, PANEL, dim=True, align="right")

    def _draw_agent(self, frame, x, y, width, height):
        row = y
        if not self.agent_log:
            write_text(frame, x, row, width, "اكتب مهمة تحت وشغّل الوكيل — هيشتغل على مجلد العمل الحالي.",
                       MUTED, BG, dim=True, align="right")
        for entry in self.agent_log[-(height - 3):]:
            kind = entry.get("kind", "step")
            color = {"route": MUTED, "tool": USER, "confirm": DANGER, "final": OK, "error": DANGER}.get(kind, TEXT)
            wrapped = arabic.wrap_logical(entry.get("text", ""), max(8, width - 12))
            for index, logical in enumerate(wrapped):
                if row >= y + height - 3:
                    break
                prefix = f"[{kind}] " if index == 0 else "  "
                write_text(frame, x, row, width, prefix + logical, color, BG,
                           align="right" if arabic.is_rtl(logical) else "left")
                row += 1
        hint_y = y + height - 2
        for col in range(x, x + width):
            put(frame, col, hint_y, " ", None, PANEL)
        write_text(frame, x, hint_y, width, PANE_HINTS["agent"], MUTED, PANEL, dim=True, align="right")
        input_y = y + height - 1
        for col in range(x, x + width):
            put(frame, col, input_y, " ", None, PANEL)
        put_text(frame, x, input_y, "❯", ACCENT, PANEL, bold=True)
        if self.busy:
            write_text(frame, x + 2, input_y, width - 2, "… الوكيل شغال", ACCENT, PANEL, dim=True)
        elif self.input:
            write_text(frame, x + 2, input_y, width - 2, self.input, TEXT, PANEL,
                       align="right" if arabic.is_rtl(self.input) else "left")
        else:
            write_text(frame, x + 2, input_y, width - 2, "مهمة للوكيل…", MUTED, PANEL, dim=True, align="right")

    def _draw_files(self, frame, x, y, width, height):
        list_w = max(18, min(34, width // 2))
        preview_x = x + list_w + 2
        preview_w = width - list_w - 2
        write_text(frame, x, y, list_w, "مجلد العمل", ACCENT, BG, bold=True, align="right")
        visible = max(1, height - 2)
        start = max(0, min(self.file_index - visible // 2, max(0, len(self.files) - visible)))
        for offset, item in enumerate(self.files[start:start + visible]):
            row = y + 1 + offset
            index = start + offset
            active = index == self.file_index
            icon = "▸" if active else " "
            size = "—" if item["dir"] else f"{item['size'] // 1024}K"
            label = f"{icon} {item['name'][:max(6, list_w - 9)]}"
            fg = ACCENT if active else TEXT
            bg = ACTIVE_BG if active else BG
            for col in range(x, x + list_w):
                put(frame, col, row, " ", None, bg)
            write_text(frame, x, row, list_w, label, fg, bg, bold=active)
            write_text(frame, x, row, list_w, size, ACCENT if active else MUTED, bg, align="right")
        if not self.files:
            write_text(frame, x, y + 1, list_w, "المجلد فاضي", MUTED, BG, dim=True, align="right")

        if preview_w > 10:
            title = "معاينة"
            if self.files:
                title = f"معاينة: {self.files[self.file_index]['name'][:max(6, preview_w - 12)]}"
            write_text(frame, preview_x, y, preview_w, title, ACCENT, BG, bold=True,
                       align="right" if arabic.is_rtl(title) else "left")
            for offset, line in enumerate(self.file_preview[: height - 2]):
                write_text(frame, preview_x, y + 1 + offset, preview_w, line, TEXT, BG,
                           align="right" if arabic.is_rtl(line) else "left")
            if not self.file_preview:
                write_text(frame, preview_x, y + 1, preview_w, "اختار ملف بـ ↑↓", MUTED, BG, dim=True, align="right")

    def _draw_models(self, frame, x, y, width, height):
        write_text(frame, x, y, width, f"المزود النشط: {self.provider_id or 'مفيش'} • الموديل: {self.model or '—'}",
                   ACCENT, BG, bold=True, align="right")
        row = y + 2
        for provider in self.providers:
            if row >= y + height - 2:
                break
            active = provider["id"] == self.provider_id
            mark = "●" if active else "○"
            state = "جاهز" if provider["configured"] else "محتاج مفتاح"
            color = OK if provider["configured"] else DANGER
            fg = ACCENT if active else TEXT
            write_text(frame, x, row, width, f"{mark} {provider['name']}", fg, BG, bold=active)
            write_text(frame, x, row, width, f"{len(provider['models'])} موديل", MUTED, BG, align="center")
            write_text(frame, x, row, width, state, color, BG, align="right")
            row += 1
        if not self.providers:
            write_text(frame, x, y + 2, width, "مفيش مزودين متعرفين", MUTED, BG, dim=True, align="right")
        write_text(frame, x, y + height - 1, width, PANE_HINTS["models"], MUTED, BG, dim=True, align="right")

    def _draw_help(self, frame, cols, rows):
        width = min(62, cols - 6)
        height = min(15, rows - 4)
        x = max(0, (cols - width) // 2)
        y = max(0, (rows - height) // 2)
        box(frame, x, y, width, height, ACCENT, PANEL, title="المفاتيح")
        lines = [
            "Tab / Shift+Tab   التنقل بين اللوحات",
            "1 … 5             اختيار لوحة بالرقم",
            "Enter             إرسال أو تشغيل",
            "Esc               الخروج من الكتابة",
            "↑ ↓               التنقل في الملفات",
            "Ctrl+C            خروج",
            "?                 إظهار/إخفاء المساعدة",
        ]
        for index, line in enumerate(lines):
            if index >= height - 2:
                break
            write_text(frame, x + 2, y + 1 + index, width - 4, line, TEXT, PANEL, align="right")

    def _select(self, index):
        self.pane = index % len(PANES)
        pane = PANES[self.pane]
        self.typing = pane in ("chat", "assistant", "agent")
        if pane == "files":
            self.preview_file()
        if pane == "assistant":
            self.refresh_memory()

    def _debug(self, message):
        import os

        path = os.environ.get("PEACOCK_TUI_DEBUG")
        if not path:
            return
        try:
            with open(path, "a", encoding="utf-8") as handle:
                handle.write(message + "\n")
        except OSError:
            pass

    def handle(self, key):
        if key is not None:
            self._debug(f"key {key.name!r} {key.char!r} typing={self.typing} pane={self.pane} input={self.input!r}")
        if key is None:
            return True
        if key.name == "ctrl-c":
            self.quit = True
            return False
        if self.help:
            if key.name in ("esc", "enter") or (key.name == "text" and key.char in "?q"):
                self.help = False
            return True
        if key.name == "text" and key.char == "?" and not self.typing:
            self.help = True
            return True
        if key.name == "tab":
            self._select(self.pane + 1)
            return True
        if key.name == "backtab":
            self._select(self.pane - 1)
            return True
        if not self.typing:
            if key.name == "text" and key.char in "12345":
                self._select(int(key.char) - 1)
                return True
            if key.name == "text" and key.char in "qQ":
                self.quit = True
                return False
        if key.name == "esc":
            if self.typing and PANES[self.pane] in ("chat", "assistant", "agent"):
                self.typing = False
                return True
            self.quit = True
            return False

        pane = PANES[self.pane]
        if pane == "files":
            if key.name == "down" and self.files:
                self.file_index = min(len(self.files) - 1, self.file_index + 1)
                self.preview_file()
            elif key.name == "up" and self.files:
                self.file_index = max(0, self.file_index - 1)
                self.preview_file()
            elif key.name == "enter":
                self.preview_file()
            return True
        if pane == "models":
            return True

        if not self.typing:
            self.typing = True
            return True
        if key.name == "enter":
            self.submit()
            return True
        if key.name == "backspace":
            if self.cursor > 0:
                self.input = self.input[: self.cursor - 1] + self.input[self.cursor:]
                self.cursor -= 1
            return True
        if key.name == "delete":
            if self.cursor < len(self.input):
                self.input = self.input[: self.cursor] + self.input[self.cursor + 1:]
            return True
        if key.name == "left":
            self.cursor = max(0, self.cursor - 1)
            return True
        if key.name == "right":
            self.cursor = min(len(self.input), self.cursor + 1)
            return True
        if key.name == "home":
            self.cursor = 0
            return True
        if key.name == "end":
            self.cursor = len(self.input)
            return True
        if key.name == "text":
            self.input = self.input[: self.cursor] + key.char + self.input[self.cursor:]
            self.cursor += 1
            return True
        return True

    def preview_file(self):
        self.file_preview = []
        if not self.files:
            return
        item = self.files[self.file_index]
        if item["dir"]:
            try:
                self.file_preview = sorted(path.name for path in item["path"].iterdir())[:14]
            except OSError:
                self.file_preview = []
            return
        try:
            text = item["path"].read_text(encoding="utf-8", errors="replace")
        except OSError:
            return
        self.file_preview = text.splitlines()[:14]

    # ── التنفيذ ────────────────────────────────────────────────────────────
    def submit(self):
        text = self.input.strip()
        if not text or self.busy:
            return
        self.input = ""
        self.cursor = 0
        pane = PANES[self.pane]
        if pane == "chat":
            self.messages.append({"role": "user", "text": text})
            self.busy = True
            try:
                instance, model = self.provider()
                reply = (instance.generate(text, model, timeout=120) or "").strip()
                self.messages.append({"role": "assistant", "text": reply or "(رد فاضي)"})
            except SystemExit as exc:
                self.messages.append({"role": "system", "text": str(exc) or "الموديل مش متظبط"})
            except Exception as exc:
                self.messages.append({"role": "system", "text": f"خطأ: {type(exc).__name__}: {exc}"})
            finally:
                self.busy = False
        elif pane == "assistant":
            self.busy = True
            try:
                reply = self.assistant().chat(text)
                self.messages.append({"role": "user", "text": text})
                self.messages.append({"role": "assistant", "text": reply.get("reply", "")})
                self.refresh_memory()
            except SystemExit as exc:
                self.messages.append({"role": "system", "text": str(exc) or "المساعد مش متظبط"})
            except Exception as exc:
                self.messages.append({"role": "system", "text": f"خطأ: {type(exc).__name__}: {exc}"})
            finally:
                self.busy = False
            self._select(PANES.index("chat"))
        elif pane == "agent":
            self.run_agent(text)

    def run_agent(self, task):
        self.agent_log.append({"kind": "task", "text": task})
        self.busy = True
        try:
            instance, model = self.provider()
            from core.agent.loop import AgentLoop

            def on_event(entry):
                self.agent_log.append({"kind": entry.get("kind", "step"), "text": entry.get("text", "")})

            def confirm(name, payload):
                self.agent_log.append({"kind": "confirm", "text": f"{name}: مرفوض في واجهة التيرمنال"})
                return False

            loop = AgentLoop(instance, model, confirm=confirm, on_event=on_event, max_steps=6)
            result = loop.run(task)
            final = result.get("final") or ""
            self.agent_log.append({"kind": "final" if result.get("ok") else "error",
                                   "text": final or "انتهى بدون رد"})
            self.refresh_files()
        except SystemExit as exc:
            self.agent_log.append({"kind": "error", "text": str(exc) or "الموديل مش متظبط"})
        except Exception as exc:
            self.agent_log.append({"kind": "error", "text": f"{type(exc).__name__}: {exc}"})
        finally:
            self.busy = False

    def run(self):
        terminal = self.terminal or Terminal()
        renderer = Renderer(terminal.color_level)
        with terminal:
            while not self.quit:
                cols, rows = terminal.get_size()
                frame = self.frame(cols, rows, terminal.color_level)
                terminal.draw(renderer.frame(frame))
                key = terminal.read_key(0.4)
                if not self.handle(key):
                    break
        return 0


def run_app(version="2.0.0", show_logo=True, terminal=None):
    return PeacockUI(terminal=terminal, version=version, show_logo=show_logo).run()
