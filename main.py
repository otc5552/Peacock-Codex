import sys
import traceback
from pathlib import Path


LOG_FILE = Path(__file__).resolve().parent / "log.txt"


def log_error(exc: BaseException) -> None:
    LOG_FILE.write_text(
        "".join(traceback.format_exception(type(exc), exc, exc.__traceback__)),
        encoding="utf-8",
    )


def main():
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
