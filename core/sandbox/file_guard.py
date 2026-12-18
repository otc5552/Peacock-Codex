
class FileGuard:

    BLOCKED = [

        "C:/Windows",

        "/etc",

        "/bin"
    ]

    def is_safe(
        self,
        path
    ):

        for blocked in self.BLOCKED:

            if blocked in path:

                return False

        return True
