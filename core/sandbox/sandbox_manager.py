
from core.sandbox.python_sandbox import PythonSandbox

from core.sandbox.process_monitor import ProcessMonitor

from core.sandbox.file_guard import FileGuard


class SandboxManager:

    def __init__(self):

        self.python = PythonSandbox()

        self.monitor = ProcessMonitor()

        self.guard = FileGuard()

    def execute_python(
        self,
        file
    ):

        print("\\n🛡️ Sandbox Execution\\n")

        safe = self.guard.is_safe(
            file
        )

        if not safe:

            return {

                "success": False,

                "error": "Unsafe Path"
            }

        memory_ok = self.monitor.check_memory()

        if not memory_ok:

            return {

                "success": False,

                "error": "RAM Limit Exceeded"
            }

        result = self.python.run(
            file
        )

        return result
