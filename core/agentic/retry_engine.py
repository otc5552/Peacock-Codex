
class RetryEngine:

    def should_retry(
        self,
        reflection
    ):

        return not reflection["success"]
