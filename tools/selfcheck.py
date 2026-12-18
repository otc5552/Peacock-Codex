"""فحص ذاتي لأتمتة الجهاز: python tools/selfcheck.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.automation import selfcheck


def main():
    results = selfcheck.run()
    for line in selfcheck.report_lines(results):
        print(line)
    return 0 if all(item["ok"] for item in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
