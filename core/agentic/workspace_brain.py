
import os


class WorkspaceBrain:

    def scan(
        self,
        path="workspace"
    ):

        results = []

        for root, dirs, files in os.walk(path):

            for file in files:

                results.append(
                    os.path.join(root, file)
                )

        return results
