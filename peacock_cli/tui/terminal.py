"""التيرمنال الخام: المقاس، مستوى الألوان، وقراءة المفاتيح (لينكس/ماك/ويندوز)."""
import os
import sys
import time

WINDOWS = os.name == "nt"

LEVELS = ("truecolor", "256", "16", "mono")


def detect_color_level(stream=None, environ=None):
    """أعلى مستوى ألوان التيرمنال بيدعمه، مع احترام NO_COLOR و PEACOCK_COLOR."""
    environ = os.environ if environ is None else environ
    stream = stream or sys.stdout
    forced = str(environ.get("PEACOCK_COLOR", "")).strip().lower()
    if forced in LEVELS:
        return forced
    if environ.get("NO_COLOR"):
        return "mono"
    if not getattr(stream, "isatty", lambda: False)():
        return "mono"
    term = str(environ.get("TERM", ""))
    if term == "dumb":
        return "mono"
    if str(environ.get("COLORTERM", "")).lower() in ("truecolor", "24bit"):
        return "truecolor"
    if WINDOWS:
        # ويندوز 10+ (conhost و Windows Terminal) بيدعم truecolor لما VT يكون مفعّل
        return "truecolor"
    if "256color" in term or "truecolor" in term:
        return "256"
    if term.startswith(("xterm", "screen", "tmux", "rxvt", "linux", "vt")):
        return "16"
    return "256"


class Key:
    """مفتاح واحد: اسمه (لو مفتاح خاص) والحرف (لو حرف عادي)."""

    __slots__ = ("name", "char")

    def __init__(self, name, char=""):
        self.name = name
        self.char = char

    def __repr__(self):
        return f"Key({self.name!r}, {self.char!r})"


_ESCAPES = {
    "[A": "up", "[B": "down", "[C": "right", "[D": "left", "[Z": "backtab",
    "[H": "home", "[F": "end", "[1~": "home", "[4~": "end", "[7~": "home", "[8~": "end",
    "[3~": "delete", "[5~": "pgup", "[6~": "pgdn",
    "OP": "f1", "OQ": "f2", "OR": "f3", "OS": "f4",
    "[11~": "f1", "[12~": "f2", "[13~": "f3", "[14~": "f4", "[15~": "f5",
    "[17~": "f6", "[18~": "f7", "[19~": "f8", "[20~": "f9", "[21~": "f10",
    "[23~": "f11", "[24~": "f12", "OM": "enter",
}

_WINDOWS_CODES = {
    "H": "up", "P": "down", "M": "right", "K": "left", "G": "home", "O": "end",
    "I": "pgup", "Q": "pgdn", "S": "delete", "R": "insert",
    ";": "f1", "<": "f2", "=": "f3", ">": "f4", "?": "f5", "@": "f6",
    "A": "f7", "B": "f8", "C": "f9", "D": "f10", "E": "f11", "F": "f12",
}


class Terminal:
    """مدخل/مخرج التيرمنال في الوضع الخام."""

    def __init__(self, stream=None, color_level=None):
        self.stream = stream or sys.stdout
        self.color_level = color_level or detect_color_level(self.stream)
        self._saved = None
        self._buffer = b""
        self.size = (80, 24)

    # ── دورة الحياة ─────────────────────────────────────────────────────────
    def open(self):
        self.size = self.get_size()
        if WINDOWS:
            self._enable_windows_console()
        else:
            self._saved = self._enter_raw()
        self.write("\x1b[?1049h\x1b[?25l\x1b[2J\x1b[H")
        return self

    def close(self):
        try:
            self.write("\x1b[?25h\x1b[?1049l")
        finally:
            if not WINDOWS and self._saved is not None:
                self._restore_raw(self._saved)
                self._saved = None

    def __enter__(self):
        return self.open()

    def __exit__(self, *exc_info):
        self.close()
        return False

    def _enable_windows_console(self):
        try:
            import ctypes

            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_uint32()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                # ENABLE_VIRTUAL_TERMINAL_PROCESSING | DISABLE_NEWLINE_AUTO_RETURN
                kernel32.SetConsoleMode(handle, mode.value | 0x0004 | 0x0008)
        except Exception:
            pass
        try:
            self.stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    def _enter_raw(self):
        import termios
        import tty

        fd = self.stream.fileno()
        saved = termios.tcgetattr(fd)
        tty.setraw(fd)
        return saved

    def _restore_raw(self, saved):
        import termios

        try:
            termios.tcsetattr(self.stream.fileno(), termios.TCSADRAIN, saved)
        except Exception:
            pass

    # ── الشاشة ─────────────────────────────────────────────────────────────
    def get_size(self):
        try:
            size = os.get_terminal_size(self.stream.fileno())
            return (max(20, size.columns), max(8, size.lines))
        except Exception:
            pass
        try:
            import shutil

            size = shutil.get_terminal_size((80, 24))
            return (max(20, size.columns), max(8, size.lines))
        except Exception:
            return (80, 24)

    def write(self, text):
        self.stream.write(text)
        self.stream.flush()

    def draw(self, text):
        """رسم إطار كامل من غير وميض: البيت، الإطار، وبعدين مسح الباقي."""
        self.write("\x1b[H" + text + "\x1b[0m\x1b[J")

    # ── المفاتيح ───────────────────────────────────────────────────────────
    def read_key(self, timeout=0.5):
        return self._read_windows(timeout) if WINDOWS else self._read_posix(timeout)

    def _read_posix(self, timeout):
        import select

        fd = self.stream.fileno()
        deadline = time.monotonic() + timeout
        while True:
            # لو فيه بايتات متبقية من قراءة سابقة، فكّها الأول قبل ما نستنى جديد
            if self._buffer:
                key = self._parse_posix()
                if key is not None:
                    return key
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return None
            ready, _, _ = select.select([fd], [], [], remaining)
            if not ready:
                return None
            chunk = os.read(fd, 64)
            if not chunk:
                return Key("eof")
            self._buffer += chunk
            key = self._parse_posix()
            if key is not None:
                return key

    def _parse_posix(self):
        data = self._buffer
        if not data:
            return None
        if data[0:1] == b"\x1b":
            if len(data) == 1:
                self._buffer = b""
                return Key("esc")
            if data[1:2] in (b"[", b"O"):
                for length in (3, 4, 5, 6):
                    candidate = data[:length].decode("latin-1")
                    if candidate[1:] in _ESCAPES:
                        self._buffer = data[length:]
                        return Key(_ESCAPES[candidate[1:]])
                index = 2
                while index < len(data) and not (0x40 <= data[index] <= 0x7E):
                    index += 1
                self._buffer = data[index + 1:]
                return Key("unknown")
            self._buffer = data[1:]
            return Key("esc")

        for length in (1, 2, 3, 4):
            if len(data) < length:
                break
            try:
                char = data[:length].decode("utf-8")
            except UnicodeDecodeError:
                continue
            self._buffer = data[length:]
            if char == "\x03":
                return Key("ctrl-c")
            if char in ("\r", "\n"):
                return Key("enter")
            if char == "\t":
                return Key("tab")
            if char in ("\x7f", "\x08"):
                return Key("backspace")
            if char == "\x1b":
                return Key("esc")
            if char < " ":
                return Key("ctrl-" + chr(ord(char) + 96))
            return Key("text", char)
        return None

    def _read_windows(self, timeout):
        import msvcrt

        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if not msvcrt.kbhit():
                time.sleep(0.02)
                continue
            char = msvcrt.getwch()
            if char in ("\x00", "\xe0"):
                code = msvcrt.getwch()
                return Key(_WINDOWS_CODES.get(code, "unknown"))
            if char == "\x03":
                return Key("ctrl-c")
            if char in ("\r", "\n"):
                return Key("enter")
            if char == "\t":
                return Key("tab")
            if char in ("\x7f", "\x08"):
                return Key("backspace")
            if char == "\x1b":
                return Key("esc")
            if char < " ":
                return Key("ctrl-" + chr(ord(char) + 96))
            return Key("text", char)
        return None
