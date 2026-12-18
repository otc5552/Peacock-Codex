
import subprocess

from core.sandbox.runtime_limits import RuntimeLimits


class PythonSandbox:

    def run(
        self,
        file
    ):

        try:

            result = subprocess.run(

                ["python", file],

                capture_output=True,

                text=True,

                timeout=RuntimeLimits.TIMEOUT
            )

            return {

                "success": True,

                "stdout": result.stdout,

                "stderr": result.stderr
            }

        except subprocess.TimeoutExpired:

            return {

                "success": False,

                "error": "Execution Timeout"
            }

        except Exception as e:

            return {

                "success": False,

                "error": str(e)
            }
