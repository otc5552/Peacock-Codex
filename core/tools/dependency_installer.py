
import subprocess
import re


class DependencyInstaller:

    def install_missing(
        self,
        error
    ):

        match = re.search(

            r"No module named '(.+?)'",

            error
        )

        if not match:

            return None

        module = match.group(1)

        print(f"\\n📦 Installing: {module}")

        result = subprocess.run(

            ["pip", "install", module],

            capture_output=True,
            text=True
        )

        return {
            "module": module,
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
