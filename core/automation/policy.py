"""
تصنيف خطورة أي خطوة على الجهاز + سجل تدقيق لكل حركة.

القاعدة من مرحلة الأمان الأولى: أوامر Shell بتستنى موافقة افتراضيًا،
ما عدا قائمة قراءة ضيقة من غير أي تركيب أو إعادة توجيه. الحذف والكتابة
فوق ملفات موجودة والتحكم في الجهاز بيحتاجوا موافقة صريحة، لأن قائمة
أنماط الحذف لوحدها قابلة للتجاوز بصيغ تانية.
"""
import json
import os
import re
import time
from pathlib import Path

# أنماط خطورة صريحة لرسالة أوضح للمستخدم. دي مش الحدود الوحيدة:
# أي Shell برة قائمة القراءة بيحتاج تأكيد حتى لو ما طابقش نمطًا منها.
CONFIRM_PATTERNS = [
    # حذف ملفات ومجلدات — لينكس/ماك
    r"\brm\b", r"\bunlink\b", r"\bshred\b", r"\brmdir\b", r"\btrash\b",
    # حذف — ويندوز
    r"\bdel\b", r"\berase\b", r"\brd\b", r"\bdeltree\b",
    r"\bRemove-Item\b", r"\bRemove-ItemProperty\b", r"\bClear-Content\b",
    # تفريغ سلة المحذوفات
    r"\bClear-RecycleBin\b", r"\bEmpty-RecycleBin\b", r"\$Recycle\.Bin\b",
    r"\bRecycle\s*Bin\b", r"\.local/share/Trash\b", r"\bNukeRecycleBin\b",
    # حذف جوه git وأدوات مشابهة
    r"\bgit\s+clean\b", r"\bgit\s+rm\b",
    # حذف بالقوة على مستوى القرص
    r"\bformat\s+[a-z]:", r"\bdiskpart\b", r"\bmkfs\b", r"\bdd\s+if=",
    # صيغ حذف وتدمير كانت بتعدي قبل كده
    r"\bfind\b[^\n]*\s-delete\b", r"\bgit\s+reset\s+--hard\b",
    r"\bshutil\.rmtree\b", r"\bos\.(remove|unlink|rmdir)\b",
    r"\bPath\([^)]*\)\.unlink\b", r"\bshutdown\b", r"\breboot\b",
    r"\bStop-Computer\b", r"\bRestart-Computer\b",
    r"\b(curl|wget|Invoke-WebRequest|iwr)\b[^\n]*\|\s*(sh|bash|powershell|iex)\b",
    r"\bInvoke-Expression\b", r"\biex\b", r"\bSet-Content\b", r"\bOut-File\b",
    r"\bSend-MailMessage\b",
]

_CONFIRM_RE = [re.compile(p, re.IGNORECASE) for p in CONFIRM_PATTERNS]

# خطوات التحكم العادية: آمنة بطبيعتها
SAFE_ACTIONS = {
    "screenshot", "move", "click", "double_click", "right_click", "type", "keys",
    "scroll", "focus", "open", "wait", "done",
}


# أوامر قراءة بس، من غير تركيب أوامر أو إعادة توجيه أو استبدال
_READ_ONLY_SHELL = re.compile(
    r"^(ls|dir|pwd|whoami|hostname|date|echo|Get-Process|Get-Date|Get-Location|"
    r"Get-ChildItem|git\s+(status|log|branch)|python3?\s+--version|"
    r"pip\s+list|node\s+--version)(\s+[^;&|><`$\n]*)?$",
    re.IGNORECASE,
)


def classify(action, payload=None):
    """يرجع {'risk': 'safe'|'confirm', 'reason': نص}."""
    action = str(action or "").strip().lower()
    payload = payload or {}
    text = " ".join(str(v) for v in payload.values()) if isinstance(payload, dict) else str(payload)

    for pattern in _CONFIRM_RE:
        match = pattern.search(text)
        if match:
            return {
                "risk": "confirm",
                "reason": f"الأمر فيه حاجة مش بتترجع: «{match.group(0)}»",
            }

    if action in ("shell", "run_shell", "powershell"):
        command = ""
        if isinstance(payload, dict):
            command = str(payload.get("command") or "").strip()
        if command and _READ_ONLY_SHELL.match(command):
            return {"risk": "safe", "reason": "أمر قراءة من القائمة المسموحة"}
        return {"risk": "confirm", "reason": "أمر Shell برة قائمة القراءة الآمنة"}

    if action in SAFE_ACTIONS:
        return {"risk": "safe", "reason": "خطوة تحكم عادية"}

    return {"risk": "confirm", "reason": f"خطوة مش معروفة: {action}"}


def audit_path():
    # برة مجلد عمل الوكيل عشان أدواته ما تقدرش تعدّل السجل أو تمسحه
    home = Path(os.environ.get("PEACOCK_HOME") or Path.home() / ".peacock-codex").expanduser()
    folder = home / "automation"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "audit.jsonl"


def log(action, payload=None, risk="safe", decision="auto", ok=True, output="", extra=None,
        raise_on_error=False):
    """يسجل كل حركة في ملف JSONL عشان المستخدم يقدر يراجعها."""
    entry = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "action": str(action),
        "payload": _trim(payload),
        "risk": risk,
        "decision": decision,
        "ok": bool(ok),
        "output": str(output)[:500],
    }
    if extra:
        entry["extra"] = _trim(extra)
    try:
        path = audit_path()
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return str(path)
    except Exception as exc:
        if raise_on_error:
            raise
        return f"تعذر تسجيل الحركة: {exc}"


def recent(limit=20):
    """آخر الحركات المسجلة."""
    try:
        path = audit_path()
        if not path.is_file():
            return []
        lines = path.read_text(encoding="utf-8").splitlines()[-limit:]
        entries = []
        for line in lines:
            if not line.strip():
                continue
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                continue  # سطر تالف ما يخفيش باقي السجل
        return entries
    except Exception:
        return []


def _trim(value):
    if isinstance(value, dict):
        trimmed = {}
        for key, item in value.items():
            if any(word in str(key).lower()
                   for word in ("key", "token", "secret", "password", "authorization")):
                trimmed[key] = "***"
            elif isinstance(item, (int, float, bool)):
                trimmed[key] = item
            else:
                trimmed[key] = str(item)[:300]
        return trimmed
    return str(value)[:300]
