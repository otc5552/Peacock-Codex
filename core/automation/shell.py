"""تشغيل أوامر PowerShell على ويندوز، وbash على لينكس وماك."""
import subprocess
import time

from . import platform_backend
from . import policy

DEFAULT_TIMEOUT = 120


def shell_command():
    backend = platform_backend.name()
    if backend == "windows":
        return ["powershell", "-NoProfile", "-NonInteractive", "-Command"]
    return ["/bin/bash", "-lc"]


def run(command, timeout=DEFAULT_TIMEOUT, cwd=None, approved=False):
    """ينفذ أمر ويرجع كود الخروج والمخرجات.

    أي أمر برة قائمة القراءة بيترفض هنا إلا لو المستدعي أخد موافقة
    المستخدم ومرر approved=True.
    """
    command = str(command or "").strip()
    if not command:
        raise ValueError("مفيش أمر أتنفذ.")

    verdict = policy.classify("shell", {"command": command})
    if verdict["risk"] == "confirm" and not approved:
        policy.log("shell", {"command": command}, risk="confirm", decision="blocked",
                   ok=False, output=verdict["reason"])
        raise PermissionError(f"الأمر ده محتاج موافقة: {verdict['reason']}")
    if verdict["risk"] == "confirm":
        # أمر خطير اتوافق عليه: لو السجل مش بيتكتب، ما ننفذش (fail-closed)
        try:
            policy.log("shell", {"command": command}, risk="confirm",
                       decision="approved", ok=False, output="بدء التنفيذ بعد الموافقة",
                       raise_on_error=True)
        except Exception as exc:
            raise PermissionError(f"تعذر تسجيل الموافقة في سجل التدقيق: {exc}") from exc

    started = time.time()
    try:
        result = subprocess.run(shell_command() + [command], capture_output=True, text=True,
                                timeout=timeout, cwd=cwd)
    except subprocess.TimeoutExpired:
        policy.log("shell", {"command": command}, ok=False, output="timeout")
        return {"ok": False, "exit_code": 124, "output": f"الأمر عدّى {timeout} ثانية واتوقف."}
    output = ((result.stdout or "") + ("\n" + result.stderr if result.stderr else "")).strip()
    ok = result.returncode == 0
    policy.log("shell", {"command": command}, ok=ok, output=output,
               extra={"seconds": round(time.time() - started, 2), "exit": result.returncode})
    return {"ok": ok, "exit_code": result.returncode, "output": output}
