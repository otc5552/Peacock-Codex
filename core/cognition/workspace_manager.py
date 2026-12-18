import os


class WorkspaceManager:

    def setup(self):

        folders = [
            "generated",
            "workspace",
            "exports",
            "logs"
        ]

        for folder in folders:

            os.makedirs(
                folder,
                exist_ok=True
            )

        return folders