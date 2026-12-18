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


def run(command, timeout=DEFAULT_TIMEOUT, cwd=None):
    """ينفذ أمر ويرجع كود الخروج والمخرجات. أوامر الحذف بتتوقف على التأكيد."""
    command = str(command or "").strip()
    if not command:
        raise ValueError("مفيش أمر أتنفذ.")

    verdict = policy.classify("shell", {"command": command})
    if verdict["risk"] == "confirm":
        policy.log("shell", {"command": command}, risk="confirm", decision="blocked",
                   ok=False, output=verdict["reason"])
        raise PermissionError(f"الأمر ده بيحذف حاجة، محتاج موافقة: {verdict['reason']}")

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
