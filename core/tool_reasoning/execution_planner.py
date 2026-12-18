
class ExecutionPlanner:

    def build_plan(
        self,
        tools
    ):

        steps = []

        for tool in tools:

            steps.append(

                f"Execute {tool}"
            )

        return steps
