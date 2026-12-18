"""معرفة النظام اللي بنشتغل عليه واختيار الباك إند المناسب."""
import os
import shutil
import sys


def name():
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "linux"


def has(command):
    return shutil.which(command) is not None


def display_available():
    """هل فيه شاشة نقدر نصورها ونتحكم فيها؟"""
    if name() == "windows":
        return True
    if name() == "macos":
        return True
    return bool(os.environ.get("DISPLAY"))


def summary():
    return {
        "platform": name(),
        "display": display_available(),
        "powershell": has("powershell") or has("pwsh"),
        "xdotool": has("xdotool"),
        "wmctrl": has("wmctrl"),
        "scrot": has("scrot"),
    }
