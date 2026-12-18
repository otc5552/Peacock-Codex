"""
فحص ذاتي لأتمتة الجهاز: بيقول بصراحة إيه اللي شغال وإيه اللي لأ على الجهاز ده.
بيتنفذ من التطبيق أو من سطر الأوامر: python tools/selfcheck.py
"""
import os
import sys
import time

CHECKS = ("platform", "screen", "mouse", "keyboard", "windows", "shell", "tray", "ocr", "ocr_arabic")


def _check_platform():
    from . import platform_backend

    info = platform_backend.summary()
    return True, f"{info['platform']} | شاشة: {'متاحة' if info['display'] else 'مش متاحة'}"


def _check_screen():
    from . import screen

    shot = screen.screenshot()
    size = os.path.getsize(shot["path"])
    if size < 1000:
        return False, f"الصورة صغيرة بشكل غير منطقي ({size} بايت)"
    return True, f"{shot['width']}x{shot['height']} — {shot['path']} ({size} بايت)"


def _check_mouse():
    from . import input as input_backend

    x, y = input_backend.position() if hasattr(input_backend, "position") else (None, None)
    input_backend.move(200, 200)
    time.sleep(0.2)
    input_backend.move(x or 100, y or 100)
    return True, "الماوس اتحرك ورجع"


def _check_keyboard():
    from . import input as input_backend

    input_backend.press("shift")
    return True, "مفتاح اتبعت"


def _check_windows():
    from . import apps

    windows = apps.list_windows()
    return True, f"{len(windows)} نافذة مفتوحة" + (f" — أولها: {windows[0].get('title', '')[:40]}" if windows else "")


def _check_shell():
    from . import shell

    result = shell.run("echo peacock-selfcheck")
    if not result["ok"] or "peacock-selfcheck" not in result["output"]:
        return False, f"الأمر رجع كود {result['exit_code']}: {result['output'][:120]}"
    return True, "PowerShell/bash بيرد"


def _check_tray():
    from . import platform_backend

    if not platform_backend.display_available():
        return False, "مفيش شاشة متاحة في الجلسة دي، فمفيش شريط نظام"
    try:
        import os

        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen" if platform_backend.name() == "linux" and not os.environ.get("DISPLAY") else "")
        from PyQt5.QtWidgets import QApplication, QSystemTrayIcon
    except Exception as exc:
        return False, f"PyQt5 مش متاح: {exc}"
    try:
        app = QApplication.instance() or QApplication([])
    except Exception as exc:
        return False, f"مش قادر أفتح واجهة: {type(exc).__name__}: {exc}"
    if not QSystemTrayIcon.isSystemTrayAvailable():
        return False, "مفيش شريط نظام متاح في الجلسة دي"
    return True, "شريط النظام متاح"


def _check_ocr():
    from . import ocr

    backends = ocr.available()
    if not backends:
        return False, "مفيش OCR متسطّب (rapidocr-onnxruntime أو Tesseract)"
    return True, "متاح: " + ", ".join(backends)


def _check_ocr_arabic():
    """هل بنقدر نقرا نص عربي من صورة فعلاً؟"""
    from . import ocr

    import os

    sample = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                          "assets", "branding", "arabic-ocr-sample.png")
    if not os.path.isfile(sample):
        return False, "عيّنة العربي مش موجودة في البيلد"
    result = ocr.read_text(sample)
    if not result["ok"]:
        return False, f"مفيش محرك بيقرا عربي: {result['error'][:160]}"
    arabic = [ch for ch in result["text"] if "\u0600" <= ch <= "\u06ff"]
    if len(arabic) < 10:
        return False, f"المحرك {result['backend']} ماقراش عربي كفاية ({len(arabic)} حرف)"
    return True, f"{result['backend']} قرا {len(arabic)} حرف عربي"


RUNNERS = {
    "platform": _check_platform,
    "screen": _check_screen,
    "mouse": _check_mouse,
    "keyboard": _check_keyboard,
    "windows": _check_windows,
    "shell": _check_shell,
    "tray": _check_tray,
    "ocr": _check_ocr,
    "ocr_arabic": _check_ocr_arabic,
}

LABELS = {
    "platform": "النظام والشاشة",
    "screen": "تصوير الشاشة",
    "mouse": "الماوس",
    "keyboard": "الكيبورد",
    "windows": "عدّ النوافذ",
    "shell": "PowerShell / shell",
    "tray": "أيقونة شريط النظام",
    "ocr": "قراءة النص من الشاشة (OCR)",
    "ocr_arabic": "قراءة النص العربي من الشاشة",
}


def run(only=None):
    """ينفذ الفحوص ويرجع نتيجة لكل واحدة."""
    results = []
    for name in (only or CHECKS):
        runner = RUNNERS.get(name)
        if runner is None:
            continue
        started = time.time()
        try:
            ok, detail = runner()
        except Exception as exc:
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        results.append({
            "check": name,
            "label": LABELS.get(name, name),
            "ok": bool(ok),
            "detail": str(detail)[:300],
            "seconds": round(time.time() - started, 2),
        })
    return results


def report_lines(results):
    lines = []
    for item in results:
        mark = "PASS" if item["ok"] else "FAIL"
        lines.append(f"[{mark}] {item['label']}: {item['detail']}")
    passed = sum(1 for item in results if item["ok"])
    lines.append(f"\n{passed}/{len(results)} شغال على {sys.platform}")
    return lines
