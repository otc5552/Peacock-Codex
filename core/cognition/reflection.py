class ReflectionEngine:

    def review(self, output):

        if "error" in str(output).lower():

            return {
                "success": False,
                "retry": True
            }

        return {
            "success": True,
            "retry": False
        }