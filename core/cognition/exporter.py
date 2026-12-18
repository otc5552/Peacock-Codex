import shutil
import os


class Exporter:

    def export_project(
        self,
        source,
        name
    ):

        os.makedirs(
            "exports",
            exist_ok=True
        )

        destination = f"exports/{name}"

        shutil.copy(
            source,
            destination
        )

        return destination