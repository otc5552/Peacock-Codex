
import psutil


class ProcessMonitor:

    def check_memory(
        self,
        limit_mb=500
    ):

        memory = psutil.virtual_memory()

        used = memory.used / (1024 * 1024)

        return used < limit_mb
