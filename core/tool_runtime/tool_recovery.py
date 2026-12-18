class ToolRecovery:

    def recover(

        self,

        observation
    ):

        if not observation["success"]:

            return {

                "retry": True
            }

        return {

            "retry": False
        }