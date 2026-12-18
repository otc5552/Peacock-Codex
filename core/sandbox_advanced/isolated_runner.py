from core.sandbox_advanced.timeout_guard import TimeoutGuard

from core.sandbox_advanced.command_filter import CommandFilter


class IsolatedRunner:

    def __init__(self):

        self.timeout = TimeoutGuard()

        self.filter = CommandFilter()

    def run(

        self,

        command
    ):

        safe = self.filter.validate(
            command
        )

        if not safe:

            return {

                "success": False,

                "error": "Blocked Command"
            }

        return self.timeout.run(
            command
        )