class PersonalizationEngine:

    def personalize(

        self,

        response,

        profile
    ):

        if profile["style"] == "egyptian":

            response = (

                "بص يا هندسة 😄🔥\n\n"

                + response
            )

        if profile["motivation"]:

            response += (

                "\n\n🚀 كمّل بالطريقة دي"
            )

        return response