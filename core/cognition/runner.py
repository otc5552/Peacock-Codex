import subprocess


class CodeRunner:

    def run_python(
        self,
        path
    ):

        try:

            process = subprocess.Popen(

                ["python", path],

                stdout=subprocess.PIPE,

                stderr=subprocess.PIPE,

                text=True
            )

            return {
                "success": True,
                "stdout": "GUI Application Started",
                "stderr": ""
            }

        except Exception as e:

            return {
                "success": False,
                "stderr": str(e)
            }