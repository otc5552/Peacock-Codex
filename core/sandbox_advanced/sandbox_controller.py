from core.sandbox_advanced.cpu_guard import CPUGuard

from core.sandbox_advanced.memory_guard import MemoryGuard

from core.sandbox_advanced.process_killer import ProcessKiller

from core.sandbox_advanced.isolated_runner import IsolatedRunner


class SandboxController:

    def __init__(self):

        self.cpu = CPUGuard()

        self.memory = MemoryGuard()

        self.killer = ProcessKiller()

        self.runner = IsolatedRunner()

    def execute(

        self,

        command
    ):

        cpu_ok = self.cpu.check()

        memory_ok = self.memory.check()

        if not cpu_ok:

            return {

                "success": False,

                "error": "High CPU Usage"
            }

        if not memory_ok:

            return {

                "success": False,

                "error": "High Memory Usage"
            }

        return self.runner.run(
            command
        )