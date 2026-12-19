"""اسم تاج الإصدار من رقم الإصدار نفسه، عشان كل بناء يتنشر على تاجه."""
import os
import re
import sys


def tag_for(version):
    return f"v{str(version).strip().lstrip('v')}-windows"


def version_from_source(root=None):
    root = root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(root, "core", "__init__.py")
    with open(path, "r", encoding="utf-8") as handle:
        match = re.search(r'^__version__\s*=\s*"([^"]+)"', handle.read(), re.MULTILINE)
    if not match:
        raise SystemExit("مفيش __version__ في core/__init__.py")
    return match.group(1)


if __name__ == "__main__":
    sys.stdout.write(tag_for(version_from_source()))
