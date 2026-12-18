
import subprocess


class VSCodeBridge:

    def open_project(
        self,
        path
    ):

        subprocess.Popen(

            f'code "{path}"',

            shell=True
        )

        return {
            "success": True
        }
