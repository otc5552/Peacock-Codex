import subprocess


class TimeoutGuard:

    def run(

        self,

        command,

        timeout=10
    ):

        try:

            result = subprocess.run(

                command,

                shell=True,

                capture_output=True,

                text=True,

                timeout=timeout
            )

            return {

                "success": True,

                "stdout": result.stdout,

                "stderr": result.stderr
            }

        except subprocess.TimeoutExpired:

            return {

                "success": False,

                "error": "Timeout"
            }