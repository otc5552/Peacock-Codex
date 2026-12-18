import os


class ProjectScanner:

    def scan(

        self,

        root="."
    ):

        result = []

        for path, dirs, files in os.walk(root):

            for file in files:

                if file.endswith(".py"):

                    result.append(

                        os.path.join(
                            path,
                            file
                        )
                    )

        return result