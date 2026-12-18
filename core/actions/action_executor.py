
class ActionExecutor:

    def execute(
        self,
        action
    ):

        print(f"\\n⚡ Executing: {action}")

        return {
            "success": True,
            "action": action
        }
