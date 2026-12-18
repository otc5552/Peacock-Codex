class PermissionManager:

    def __init__(self):

        self.allowed_folders = [
            "generated",
            "workspace",
            "exports"
        ]

    def is_allowed(
        self,
        path
    ):

        return any(
            path.startswith(folder)
            for folder in self.allowed_folders
        )