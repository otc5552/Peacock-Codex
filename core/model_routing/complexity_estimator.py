class ComplexityEstimator:

    def estimate(

        self,

        user_input
    ):

        words = len(
            user_input.split()
        )

        if words > 100:

            return "high"

        if words > 30:

            return "medium"

        return "low"