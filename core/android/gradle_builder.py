
import subprocess


class GradleBuilder:

    def build(
        self,
        project_path
    ):

        result = subprocess.run(

            "gradlew assembleDebug",

            cwd=project_path,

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
