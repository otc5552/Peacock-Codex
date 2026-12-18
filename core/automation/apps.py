"""فتح البرامج والتحكم في نوافذها — ويندوز بـ ctypes، لينكس بـ wmctrl/xdotool."""
import subprocess
import time

from . import platform_backend
from . import policy


def open_app(command, args=None):
    """يفتح أي برنامج على الجهاز."""
    command = str(command or "").strip()
    if not command:
        raise ValueError("مفيش برنامج أفتحه.")
    parts = [command] + [str(a) for a in (args or [])]
    if platform_backend.name() == "windows":
        process = subprocess.Popen(parts, shell=True)
    else:
        process = subprocess.Popen(parts, start_new_session=True)
    policy.log("open", {"command": " ".join(parts)})
    time.sleep(1.0)
    return {"pid": process.pid, "command": " ".join(parts)}


def list_windows():
    """كل النوافذ المفتوحة."""
    backend = platform_backend.name()
    windows = []
    if backend == "windows":
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def callback(hwnd, _):
            if not user32.IsWindowVisible(hwnd):
                return True
            length = user32.GetWindowTextLengthW(hwnd)
            if length == 0:
                return True
            buffer = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buffer, length + 1)
            windows.append({"id": int(hwnd), "title": buffer.value})
            return True

        user32.EnumWindows(EnumWindowsProc(callback), 0)
        return windows

    if platform_backend.has("wmctrl"):
        result = subprocess.run(["wmctrl", "-l"], capture_output=True, text=True, timeout=15)
        for line in result.stdout.splitlines():
            parts = line.split(None, 3)
            if len(parts) == 4:
                windows.append({"id": parts[0], "title": parts[3].strip()})
    if not windows and platform_backend.has("xdotool"):
        # من غير مدير نوافذ، wmctrl مابيشوفش حاجة؛ xdotool بيسأل X مباشرة.
        result = subprocess.run(["xdotool", "search", "--onlyvisible", "--name", ""],
                                capture_output=True, text=True, timeout=15)
        for window_id in result.stdout.split():
            title = subprocess.run(["xdotool", "getwindowname", window_id],
                                   capture_output=True, text=True, timeout=10).stdout.strip()
            if title:
                windows.append({"id": window_id, "title": title})
    return windows


def active_window():
    windows = list_windows()
    if not windows:
        return {}
    if platform_backend.name() == "windows":
        import ctypes

        hwnd = ctypes.windll.user32.GetForegroundWindow()
        for window in windows:
            if int(window["id"]) == int(hwnd):
                return window
        return {"id": int(hwnd), "title": ""}
    if platform_backend.has("xdotool"):
        result = subprocess.run(["xdotool", "getactivewindow", "getwindowname"],
                                capture_output=True, text=True, timeout=10)
        return {"id": "", "title": result.stdout.strip()}
    return windows[0]


def focus_window(title):
    """يركّز على نافذة بالاسم (جزء من الاسم كفاية)."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("مفيش اسم نافذة.")
    backend = platform_backend.name()
    if backend == "windows":
        import ctypes

        target = None
        for window in list_windows():
            if title.lower() in str(window.get("title", "")).lower():
                target = window
                break
        if not target:
            return {"ok": False, "reason": f"مفيش نافذة اسمها فيه «{title}»"}
        hwnd = target["id"]
        user32 = ctypes.windll.user32
        user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        user32.SetForegroundWindow(hwnd)
        policy.log("focus", {"title": title}, ok=True)
        return {"ok": True, "window": target}

    ok = False
    if platform_backend.has("wmctrl"):
        ok = subprocess.run(["wmctrl", "-a", title], capture_output=True, text=True,
                            timeout=15).returncode == 0
    if not ok and platform_backend.has("xdotool"):
        search = subprocess.run(["xdotool", "search", "--name", title],
                                capture_output=True, text=True, timeout=15)
        for window_id in search.stdout.split():
            subprocess.run(["xdotool", "windowraise", window_id], capture_output=True, timeout=10)
            subprocess.run(["xdotool", "windowfocus", window_id], capture_output=True, timeout=10)
            subprocess.run(["xdotool", "windowactivate", window_id], capture_output=True, timeout=10)
            ok = True
    policy.log("focus", {"title": title}, ok=ok)
    return {"ok": ok, "window": {"title": title}}


def close_window(title):
    """يقفل نافذة — من غير حذف أي حاجة."""
    backend = platform_backend.name()
    if backend == "windows":
        import ctypes

        for window in list_windows():
            if str(title).lower() in str(window.get("title", "")).lower():
                ctypes.windll.user32.PostMessageW(int(window["id"]), 0x0010, 0, 0)  # WM_CLOSE
                policy.log("close", {"title": title}, ok=True)
                return {"ok": True}
        return {"ok": False}
    result = subprocess.run(["wmctrl", "-c", str(title)], capture_output=True, text=True, timeout=15)
    policy.log("close", {"title": title}, ok=result.returncode == 0)
    return {"ok": result.returncode == 0}
