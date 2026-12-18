
class ActionEngine:

    def decide_next_action(
        self,
        state
    ):

        files = state.get(
            "files",
            []
        )

        errors = state.get(
            "errors",
            []
        )

        if errors:

            return "fix_errors"

        if not files:

            return "generate_project"

        return "build_project"
