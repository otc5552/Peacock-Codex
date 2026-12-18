"""التحكم في الماوس والكيبورد — ويندوز بـ ctypes، لينكس بـ xdotool."""
import subprocess
import time

from . import platform_backend
from . import policy


# ── ويندوز ───────────────────────────────────────────────────────────────────
def _win_input():
    import ctypes
    from ctypes import wintypes

    ULONG_PTR = ctypes.POINTER(wintypes.ULONG)

    class MOUSEINPUT(ctypes.Structure):
        _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                    ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                    ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]

    class INPUT(ctypes.Structure):
        class _U(ctypes.Union):
            _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT)]
        _anonymous_ = ("u",)
        _fields_ = [("type", wintypes.DWORD), ("u", _U)]

    return ctypes, wintypes, INPUT


def _win_send_mouse(flags, dx=0, dy=0, data=0):
    ctypes, wintypes, INPUT = _win_input()
    extra = INPUT()
    extra.type = 0  # INPUT_MOUSE
    extra.mi = (0, 0, 0, 0, 0, None)
    item = INPUT()
    item.type = 0
    item.mi.dx = int(dx)
    item.mi.dy = int(dy)
    item.mi.mouseData = int(data)
    item.mi.dwFlags = int(flags)
    ctypes.windll.user32.SendInput(1, ctypes.byref(item), ctypes.sizeof(INPUT))


def _win_key(vk, up=False):
    ctypes, wintypes, INPUT = _win_input()
    item = INPUT()
    item.type = 1  # INPUT_KEYBOARD
    item.ki.wVk = int(vk)
    item.ki.wScan = 0
    item.ki.dwFlags = 0x0002 if up else 0
    ctypes.windll.user32.SendInput(1, ctypes.byref(item), ctypes.sizeof(INPUT))


VK = {
    "ctrl": 0x11, "control": 0x11, "alt": 0x12, "shift": 0x10, "win": 0x5B,
    "enter": 0x0D, "return": 0x0D, "tab": 0x09, "esc": 0x1B, "escape": 0x1B,
    "space": 0x20, "backspace": 0x08, "delete": 0x2E, "home": 0x24, "end": 0x23,
    "pageup": 0x21, "pagedown": 0x22, "up": 0x26, "down": 0x28, "left": 0x25, "right": 0x27,
    "f1": 0x70, "f2": 0x71, "f3": 0x72, "f4": 0x73, "f5": 0x74, "f6": 0x75,
}


def _win_press(keys):
    parts = [part.strip().lower() for part in str(keys).replace("+", " ").split() if part.strip()]
    codes = []
    for part in parts:
        if part in VK:
            codes.append(VK[part])
        elif len(part) == 1:
            codes.append(ord(part.upper()))
        else:
            raise ValueError(f"مفتاح مش معروف: {part}")
    for code in codes:
        _win_key(code)
    for code in reversed(codes):
        _win_key(code, up=True)


def _win_type(text):
    import ctypes
    from ctypes import wintypes

    _, _, INPUT = _win_input()
    for char in str(text):
        for up in (False, True):
            item = INPUT()
            item.type = 1
            item.ki.wVk = 0
            item.ki.wScan = ord(char)
            item.ki.dwFlags = 0x0004 | (0x0002 if up else 0)  # KEYEVENTF_UNICODE
            ctypes.windll.user32.SendInput(1, ctypes.byref(item), ctypes.sizeof(INPUT))


# ── لينكس ────────────────────────────────────────────────────────────────────
def _xdo(*args):
    result = subprocess.run(["xdotool", *[str(a) for a in args]], capture_output=True, text=True, timeout=20)
    if result.returncode != 0:
        raise RuntimeError(f"xdotool فشل: {result.stderr.strip()[:200]}")
    return result.stdout


# ── الواجهة العامة ───────────────────────────────────────────────────────────
def move(x, y):
    if platform_backend.name() == "windows":
        _win_send_mouse(0x0001 | 0x8000 | 0x4000, int(x) * 65535 // max(1, _screen()[0]),
                        int(y) * 65535 // max(1, _screen()[1]))
    else:
        _xdo("mousemove", int(x), int(y))
    policy.log("move", {"x": x, "y": y})
    return f"الماوس اتحرك لـ ({x}, {y})"


def click(x=None, y=None, button="left", clicks=1):
    if x is not None and y is not None:
        move(x, y)
        time.sleep(0.15)
    if platform_backend.name() == "windows":
        down = {"left": 0x0002, "right": 0x0008, "middle": 0x0020}.get(button, 0x0002)
        up = {"left": 0x0004, "right": 0x0010, "middle": 0x0040}.get(button, 0x0004)
        for _ in range(int(clicks)):
            _win_send_mouse(down)
            _win_send_mouse(up)
            time.sleep(0.05)
    else:
        _xdo("click", "--repeat", int(clicks), button)
    policy.log("click", {"x": x, "y": y, "button": button, "clicks": clicks})
    return f"ضغط {button} × {clicks} على ({x}, {y})"


def scroll(amount, x=None, y=None):
    if x is not None and y is not None:
        move(x, y)
    if platform_backend.name() == "windows":
        _win_send_mouse(0x0800, data=int(amount) * 120)
    else:
        _xdo("click", "--repeat", max(1, abs(int(amount))), "4" if int(amount) > 0 else "5")
    policy.log("scroll", {"amount": amount})
    return f"سكرول {amount}"


def type_text(text):
    if platform_backend.name() == "windows":
        _win_type(text)
    else:
        _xdo("type", "--delay", "20", str(text))
    policy.log("type", {"text": str(text)[:200]})
    return f"كتبت {len(str(text))} حرف"


def press(keys):
    if platform_backend.name() == "windows":
        _win_press(keys)
    else:
        parts = [part.strip() for part in str(keys).replace("+", " ").split() if part.strip()]
        _xdo("key", "+".join(parts))
    policy.log("keys", {"keys": keys})
    return f"ضغطت {keys}"


def position():
    """مكان الماوس الحالي."""
    if platform_backend.name() == "windows":
        import ctypes
        from ctypes import wintypes

        point = wintypes.POINT()
        ctypes.windll.user32.GetCursorPos(ctypes.byref(point))
        return point.x, point.y
    out = _xdo("getmouselocation")
    parts = dict(item.split(":") for item in out.split() if ":" in item)
    return int(parts.get("x", 0)), int(parts.get("y", 0))


def _screen():
    from .screen import screen_size

    return screen_size()
