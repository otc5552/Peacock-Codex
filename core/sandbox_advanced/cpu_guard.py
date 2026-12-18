import psutil


class CPUGuard:

    def check(

        self,

        limit=90
    ):

        usage = psutil.cpu_percent()

        return usage < limit