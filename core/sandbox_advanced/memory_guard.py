import psutil


class MemoryGuard:

    def check(

        self,

        limit=90
    ):

        usage = psutil.virtual_memory().percent

        return usage < limit