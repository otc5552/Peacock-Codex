class CriticAgent:

    def critique(

        self,

        result
    ):

        if not result.get(
            "approved",
            False
        ):

            return {

                "retry": True,

                "reason":
                result["issues"]
            }

        return {

            "retry": False
        }