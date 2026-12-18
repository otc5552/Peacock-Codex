"""
تصنيف خطورة أي خطوة على الجهاز + سجل تدقيق لكل حركة.

القاعدة: الخطوات العادية بتشتغل لوحدها، والخطوات اللي بتمسح أو بتدفع أو بتبعت
لحد أو بتغيّر إعدادات النظام لازم تتوقف وتاخد موافقة صريحة.
"""
import json
import re
import time
from pathlib import Path

# أنماط الخطورة: أي أمر فيه واحد من دول مش بيشتغل من غير تأكيد.
# القاعدة اللي اتفق عليها المستخدم: الحذف بس هو اللي بيستنى موافقة.
# حذف ملف، حذف مجلد، أو تفريغ سلة المحذوفات — في ويندوز أو لينكس أو ماك.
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
]

_CONFIRM_RE = [re.compile(p, re.IGNORECASE) for p in CONFIRM_PATTERNS]

# خطوات التحكم العادية: آمنة بطبيعتها
SAFE_ACTIONS = {
    "screenshot", "move", "click", "double_click", "right_click", "type", "keys",
    "scroll", "focus", "open", "wait", "done",
}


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
        # أوامر القراءة العادية (dir, ls, echo, Get-Process) بتعدي من غير سؤال
        return {"risk": "safe", "reason": "أمر قراءة عادي"}

    if action in SAFE_ACTIONS:
        return {"risk": "safe", "reason": "خطوة تحكم عادية"}

    return {"risk": "confirm", "reason": f"خطوة مش معروفة: {action}"}


def audit_path():
    from core.agent import tools as agent_tools

    folder = Path(agent_tools.workspace()) / ".automation"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "audit.jsonl"


def log(action, payload=None, risk="safe", decision="auto", ok=True, output="", extra=None):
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
        return f"تعذر تسجيل الحركة: {exc}"


def recent(limit=20):
    """آخر الحركات المسجلة."""
    try:
        path = audit_path()
        if not path.is_file():
            return []
        lines = path.read_text(encoding="utf-8").splitlines()[-limit:]
        return [json.loads(line) for line in lines if line.strip()]
    except Exception:
        return []


def _trim(value):
    if isinstance(value, dict):
        return {k: (str(v)[:300] if not isinstance(v, (int, float, bool)) else v)
                for k, v in value.items()}
    return str(value)[:300]
