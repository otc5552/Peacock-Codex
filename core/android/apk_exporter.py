
import os


class APKExporter:

    def find_apk(
        self,
        project_path
    ):

        for root, dirs, files in os.walk(project_path):

            for file in files:

                if file.endswith(".apk"):

                    return os.path.join(
                        root,
                        file
                    )

        return None
