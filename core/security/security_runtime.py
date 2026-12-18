class SecurityRuntime:

    BLOCKED = [

        "format c:",

        "del /f",

        "shutdown",

        "rm -rf"
    ]

    def check(

        self,

        command
    ):

        cmd = command.lower()

        for item in self.BLOCKED:

            if item in cmd:

                return False

        return True