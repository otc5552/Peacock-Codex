"""Terminal Tools - أدوات تنفيذ الأوامر"""
import subprocess
import sys
from typing import Dict, Any


def run_python_file(path: str, args: list = None) -> Dict[str, Any]:
    """تشغيل ملف Python"""
    cmd = [sys.executable, path]
    if args:
        cmd.extend(args)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300
        )
        return {
            "status": "نجح" if result.returncode == 0 else "فشل",
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        }
    except subprocess.TimeoutExpired:
        return {
            "status": "فشل",
            "error": "انتهت مهلة الوقت",
            "returncode": 124
        }
    except Exception as e:
        return {
            "status": "فشل",
            "error": str(e),
            "returncode": 1
        }


def run_command(command: str, shell: bool = False, timeout: int = 300) -> Dict[str, Any]:
    """Execute a system command in a sandboxed subprocess.

    The function enforces a whitelist of allowed binaries, applies a timeout
    and (on POSIX) limits CPU and memory usage.  It returns a dictionary with
    ``stdout``, ``stderr`` and ``returncode``.  Errors are reported with an
    ``error`` key.
    """
    # ------------------------------------------------------------------
    # 1️⃣ Whitelist validation
    # ------------------------------------------------------------------
    allowed_binaries = {"python", "python3", "node", "npm", "cargo", "git", "bash", "cmd", "powershell"}
    # Determine the executable name without invoking a shell.
    first_token = command.split()[0] if isinstance(command, str) else ""
    if first_token not in allowed_binaries:
        return {"error": f"Command '{first_token}' is not permitted in sandbox."}

    # ------------------------------------------------------------------
    # 2️⃣ Build argument list
    # ------------------------------------------------------------------
    if isinstance(command, str) and not shell:
        args = command.split()
    else:
        args = command

    # ------------------------------------------------------------------
    # 3️⃣ Resource limits (POSIX only)
    # ------------------------------------------------------------------
    preexec_fn = None
    if sys.platform != "win32":
        import resource

        def limit_resources():  # pragma: no cover – platform specific
            # CPU time limit (seconds)
            resource.setrlimit(resource.RLIMIT_CPU, (timeout + 5, timeout + 5))
            # Memory limit ~200 MiB
            mem_bytes = 200 * 1024 * 1024
            resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))

        preexec_fn = limit_resources

    try:
        completed = subprocess.run(
            args,
            capture_output=True,
            text=True,
            shell=shell,
            timeout=timeout,
            preexec_fn=preexec_fn,
        )
        return {
            "stdout": completed.stdout,
            "stderr": completed.stderr,
            "returncode": completed.returncode,
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "error": "TimeoutExpired",
            "stdout": exc.stdout or "",
            "stderr": exc.stderr or "",
            "returncode": 124,
        }
    except Exception as exc:
        return {"error": str(exc)}


class TerminalTools:
    """أدوات Terminal المتقدمة"""

    def run(self, command):

        try:

            result = subprocess.run(

                command,

                shell=True,

                capture_output=True,

                text=True
            )

            return {

                "success": True,

                "stdout": result.stdout,

                "stderr": result.stderr
            }

        except Exception as e:

            return {

                "success": False,

                "error": str(e)
            }