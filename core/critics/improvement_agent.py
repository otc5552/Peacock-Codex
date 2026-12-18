
class ImprovementAgent:

    def improve(
        self,
        code,
        feedback
    ):

        improved = code

        for item in feedback:

            if "eval" in item:

                improved = improved.replace(

                    "eval(",

                    "# safer_eval("
                )

        return improved
