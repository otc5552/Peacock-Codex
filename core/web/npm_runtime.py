
import subprocess


class NPMRuntime:

    def install(
        self,
        path
    ):

        result = subprocess.run(

            "npm install",

            cwd=path,

            shell=True,

            capture_output=True,

            text=True
        )

        return {

            "success":
            result.returncode == 0,

            "stdout":
            result.stdout,

            "stderr":
            result.stderr
        }

    def run_dev(
        self,
        path
    ):

        subprocess.Popen(

            "npm run dev",

            cwd=path,

            shell=True
        )

        return {
            "success": True
        }
