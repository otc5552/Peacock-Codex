class AutoTester:

    def analyze_output(
        self,
        result
    ):

        if result.get("success"):

            return {
                "status": "passed"
            }

        return {
            "status": "failed",
            "error": result.get("stderr")
        }