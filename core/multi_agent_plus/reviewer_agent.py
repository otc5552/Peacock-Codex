class ReviewerAgent:

    def review(

        self,

        code
    ):

        issues = []

        if "print(" in code:

            issues.append(
                "Too Many Prints"
            )

        return {

            "approved":
            len(issues) == 0,

            "issues":
            issues
        }