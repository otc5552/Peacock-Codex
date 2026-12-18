"""
فحص وجود إصدار أحدث على GitHub Releases.

بيانات المستخدم (الذاكرة والتذكيرات والإعدادات) عايشة في ~/.peacock-codex،
برة مجلد التثبيت، فالتحديث أو إعادة التثبيت مش بيمسحها.
"""
import json
import os
import urllib.request

from core import __version__

REPO = "otc5552/Peacock-Codex"
RELEASES_API = f"https://api.github.com/repos/{REPO}/releases/latest"
TIMEOUT = 8


def _parse(version):
    parts = []
    for chunk in str(version or "").replace("v", "").split("."):
        digits = "".join(ch for ch in chunk if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts[:3]) or (0, 0, 0)


def check(timeout=TIMEOUT):
    """يرجع dict فيه متاح تحديث ولا لأ، والإصدار الأحدث ولينك التحميل."""
    result = {"current": __version__, "latest": "", "update_available": False,
              "download_url": "", "notes": "", "error": ""}
    try:
        request = urllib.request.Request(RELEASES_API, headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": f"PeacockCodex/{__version__}",
        })
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8", "replace"))
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
        return result

    latest = str(data.get("tag_name") or "").strip()
    result["latest"] = latest
    result["notes"] = str(data.get("body") or "")[:1000]
    for asset in data.get("assets") or []:
        name = str(asset.get("name") or "")
        if name.lower().endswith(".exe") or name.lower().endswith(".zip"):
            result["download_url"] = asset.get("browser_download_url") or result["download_url"]
            if name.lower().endswith(".exe"):
                break
    result["update_available"] = _parse(latest) > _parse(__version__)
    return result


def user_data_dir():
    """مكان بيانات المستخدم اللي التحديث لازم يحافظ عليها."""
    from core.assistant import store

    return str(store.home())
