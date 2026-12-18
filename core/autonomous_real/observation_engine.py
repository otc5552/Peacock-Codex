class ObservationEngine:

    def observe(

        self,

        result
    ):

        validation = result.get(
            "validation",
            {}
        )

        sandbox = result.get(
            "sandbox",
            {}
        )

        return {

            "valid":
            validation.get(
                "valid",
                False
            ),

            "sandbox":
            sandbox
        }