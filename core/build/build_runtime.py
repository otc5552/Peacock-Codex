import subprocess


class BuildRuntime:

    def build_python(

        self,

        file
    ):

        command = (

            f"pyinstaller --onefile {file}"
        )

        result = subprocess.run(

            command,

            shell=True,

            capture_output=True,

            text=True
        )

        return {

            "stdout": result.stdout,

            "stderr": result.stderr
        }