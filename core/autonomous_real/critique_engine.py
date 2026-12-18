class CritiqueEngine:

    def critique(

        self,

        observation
    ):

        if observation["valid"]:

            return {

                "success": True,

                "message": "Code Valid"
            }

        return {

            "success": False,

            "message": "Need Retry"
        }