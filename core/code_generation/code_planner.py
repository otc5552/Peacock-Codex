class CodePlanner:

    def plan(

        self,

        request
    ):

        steps = []

        if "واجهة" in request:

            steps.append(
                "Build UI"
            )

        if "api" in request.lower():

            steps.append(
                "Create API Layer"
            )

        steps.extend([

            "Create Logic",

            "Create Runtime",

            "Add Validation",

            "Add Error Handling"
        ])

        return steps