
class ActionReflector:

    def analyze(
        self,
        result
    ):

        if result["success"]:

            return {
                "retry": False
            }

        return {
            "retry": True
        }
