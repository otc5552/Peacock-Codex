class CommandFilter:

    BLOCKED = [

        "shutdown",

        "format",

        "del /f",

        "rd /s",

        "rm -rf",

        "taskkill",

        "reg delete"
    ]

    def validate(

        self,

        command
    ):

        cmd = command.lower()

        for blocked in self.BLOCKED:

            if blocked in cmd:

                return False

        return True