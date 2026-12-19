import os
import sys
import traceback
from datetime import datetime
from pathlib import Path


def _log_file() -> Path:
    home = Path(os.environ.get("PEACOCK_HOME") or Path.home() / ".peacock-codex").expanduser()
    return home / "logs" / "peacock-codex.log"


def log_error(exc: BaseException) -> None:
    # سجل بيتراكم في مجلد بيانات المستخدم، مش ملف بيتكتب فوقه جنب التطبيق
    try:
        target = _log_file()
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as handle:
            handle.write(f"\n[{datetime.now().isoformat(timespec='seconds')}]\n")
            handle.write("".join(traceback.format_exception(type(exc), exc, exc.__traceback__)))
    except OSError:
        pass


def main():
    if "--selfcheck" in sys.argv:
        # فحص المثبّت: من غير واجهة، وكود الخروج بيقول النتيجة
        try:
            from core.automation import selfcheck

            results = selfcheck.run()
            for line in selfcheck.report_lines(results):
                print(line)
            return 0 if all(item["ok"] for item in results) else 1
        except Exception as exc:
            log_error(exc)
            print(f"selfcheck failed: {exc}")
            return 1
    try:
        from PyQt5.QtWidgets import QApplication

        from ui.main_window import MainWindow

        app = QApplication(sys.argv)
        app.setApplicationName("Peacock Codex V2")
        window = MainWindow()
        window.show()
        return app.exec_()
    except Exception as exc:
        log_error(exc)
        return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        log_error(exc)
        sys.exit(1)
