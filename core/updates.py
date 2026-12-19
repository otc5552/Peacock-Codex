"""
فحص التحديثات وتنزيلها وتشغيل المثبّت.

بيانات المستخدم (الذاكرة والتذكيرات والإعدادات والمفاتيح) عايشة في
~/.peacock-codex، برة مجلد التثبيت، فالتحديث أو إعادة التثبيت مش بيمسحها.

حالة العرض (امتى سألنا وامتى المستخدم قال "لاحقًا") بتتحفظ في
``~/.peacock-codex/updates.json``.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from core import __version__

REPO = "otc5552/Peacock-Codex"
RELEASES_API = f"https://api.github.com/repos/{REPO}/releases/latest"
TIMEOUT = 8
PROMPT_INTERVAL_HOURS = 24
STATE_FILE = "updates.json"


# ── الإصدارات ────────────────────────────────────────────────────────────────
def _parse(version):
    parts = []
    for chunk in str(version or "").replace("v", "").split("."):
        digits = "".join(ch for ch in chunk if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts[:3]) or (0, 0, 0)


def is_newer(latest, current=None):
    return _parse(latest) > _parse(current or __version__)


# ── الفحص ────────────────────────────────────────────────────────────────────
def _pick_asset(assets):
    """المثبّت (.exe) لو موجود، وإلا أول أصل .zip/.exe."""
    candidates = [a for a in assets if str(a.get("name", "")).lower().endswith((".exe", ".zip"))]
    for asset in candidates:
        if str(asset.get("name", "")).lower().endswith(".exe"):
            return asset
    return candidates[0] if candidates else {}


def check(timeout=TIMEOUT):
    """يرجع dict فيه الإصدار الحالي والأحدث ولينك التحميل وبيانات الأصل."""
    result = {
        "current": __version__, "latest": "", "update_available": False,
        "download_url": "", "asset_name": "", "asset_size": 0, "asset_digest": "",
        "notes": "", "error": "",
    }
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
    result["notes"] = str(data.get("body") or "")[:1500]
    asset = _pick_asset(data.get("assets") or [])
    result["download_url"] = str(asset.get("browser_download_url") or "")
    result["asset_name"] = str(asset.get("name") or "")
    result["asset_size"] = int(asset.get("size") or 0)
    result["asset_digest"] = str(asset.get("digest") or "")
    result["update_available"] = bool(result["download_url"]) and is_newer(latest)
    return result


# ── حالة العرض ───────────────────────────────────────────────────────────────
def user_data_dir():
    """مكان بيانات المستخدم اللي التحديث لازم يحافظ عليها."""
    from core.assistant import store

    return str(store.home())


def state_path():
    return Path(user_data_dir()) / STATE_FILE


def load_state():
    try:
        with open(state_path(), "r", encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_state(state):
    path = state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(state, handle, indent=2, ensure_ascii=False)
    return path


def should_prompt(info, state=None, now=None, interval_hours=PROMPT_INTERVAL_HOURS):
    """نسأل بس لو فيه إصدار أحدث، وما اترفضش قريب.

    لو المستخدم قال "لاحقًا" على نفس الإصدار، بنسكت لحد ما تعدي المدة،
    أو لحد ما ينزل إصدار أحدث من اللي رفضه.
    """
    if not info or not info.get("update_available"):
        return False
    state = load_state() if state is None else state
    skipped = state.get("skipped") or {}
    if skipped.get("version") != info.get("latest"):
        return True
    now = time.time() if now is None else now
    try:
        declined_at = float(skipped.get("at") or 0)
    except (TypeError, ValueError):
        declined_at = 0
    return (now - declined_at) >= interval_hours * 3600


def record_decline(info, now=None):
    state = load_state()
    state["skipped"] = {"version": info.get("latest", ""), "at": int(now or time.time())}
    return save_state(state)


def record_check(info, now=None):
    state = load_state()
    state["last_check"] = int(now or time.time())
    state["latest_seen"] = info.get("latest", "")
    return save_state(state)


# ── التنزيل والتحقق ──────────────────────────────────────────────────────────
def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url, dest, expected_size=None, expected_digest=None, progress=None, timeout=30):
    """ينزّل الملف، ويتأكد من الحجم والبصمة، وبعدين بس بيرجّع المسار.

    لو أي خطوة فشلت بيرفع استثناء وبيمسح الملف الناقص، فمفيش ملف بايظ بيفضل على الجهاز.
    """
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(dest.suffix + ".part")
    downloaded = 0
    try:
        request = urllib.request.Request(url, headers={"User-Agent": f"PeacockCodex/{__version__}"})
        with urllib.request.urlopen(request, timeout=timeout) as response, open(part, "wb") as handle:
            total = int(response.headers.get("Content-Length") or expected_size or 0)
            while True:
                chunk = response.read(262144)
                if not chunk:
                    break
                handle.write(chunk)
                downloaded += len(chunk)
                if progress:
                    progress(downloaded, total)
        size = part.stat().st_size
        if expected_size and size != int(expected_size):
            raise ValueError(f"حجم الملف مش مطابق: متوقع {expected_size} بايت، نزل {size} بايت")
        if expected_digest and str(expected_digest).startswith("sha256:"):
            actual = _sha256(part)
            if actual != str(expected_digest).split(":", 1)[1].strip().lower():
                raise ValueError("بصمة الملف (sha256) مش مطابقة للمنشور")
        os.replace(part, dest)
        return str(dest)
    except Exception:
        try:
            if part.exists():
                part.unlink()
        except OSError:
            pass
        raise


# ── التثبيت ──────────────────────────────────────────────────────────────────
def installer_command(path):
    """أمر تشغيل المثبّت: صامت، ويقفل التطبيق القديم ويفتحه تاني بعد التثبيت."""
    if os.name != "nt":
        return None
    return [str(path), "/SILENT", "/CLOSEAPPLICATIONS", "/RESTARTAPPLICATIONS", "/NORESTART"]


def apply_update(path, dry_run=False):
    """يشغّل المثبّت اللي اتأكدنا منه. التطبيق لازم يقفل بعده."""
    command = installer_command(path)
    if command is None:
        return {
            "ok": False,
            "reason": "التثبيت التلقائي على ويندوز بس. الملف نزل واتأكد منه: " + str(path),
            "command": None,
        }
    if dry_run:
        return {"ok": True, "command": command, "dry_run": True}
    try:
        subprocess.Popen(command, close_fds=True)
    except Exception as exc:
        return {"ok": False, "reason": f"تعذر تشغيل المثبّت: {type(exc).__name__}: {exc}", "command": command}
    return {"ok": True, "command": command, "dry_run": False}


def restart_command():
    """أمر إعادة فتح التطبيق بعد التحديث."""
    if getattr(sys, "frozen", False):
        return [sys.executable]
    return None


def download_dir():
    """مكان تنزيل التحديث: مجلد مؤقت داخل بيانات المستخدم."""
    path = Path(user_data_dir()) / "updates"
    path.mkdir(parents=True, exist_ok=True)
    return path


def update_now(info, progress=None):
    """التنزيل + التحقق + تشغيل المثبّت. بيرجع dict بالنتيجة، ومابيرفعش استثناء."""
    if not info.get("update_available"):
        return {"ok": False, "reason": "مفيش إصدار أحدث."}
    if not info.get("download_url"):
        return {"ok": False, "reason": "الإصدار الأحدث مالوش ملف تحميل."}
    name = info.get("asset_name") or "PeacockCodex-Setup.exe"
    target = download_dir() / name
    try:
        path = download(
            info["download_url"], target,
            expected_size=info.get("asset_size") or None,
            expected_digest=info.get("asset_digest") or None,
            progress=progress,
        )
    except Exception as exc:
        return {"ok": False, "reason": f"التنزيل فشل: {type(exc).__name__}: {exc}"}
    result = apply_update(path)
    result["downloaded"] = True
    result["path"] = path
    result["size"] = os.path.getsize(path)
    result["version"] = info.get("latest", "")
    return result
