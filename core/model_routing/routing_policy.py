class RoutingPolicy:

    def select(

        self,

        intent,

        complexity,

        models
    ):

        if intent == "coding":

            return models["coding"]

        if intent == "reasoning":

            return models["reasoning"]

        if intent == "image":

            return models["image"]

        return models["chat"]