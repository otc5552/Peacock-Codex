import psutil


class ProcessKiller:

    def kill_high_usage(

        self,

        cpu_limit=95
    ):

        killed = []

        for proc in psutil.process_iter():

            try:

                cpu = proc.cpu_percent()

                if cpu > cpu_limit:

                    proc.kill()

                    killed.append(
                        proc.pid
                    )

            except:

                pass

        return killed