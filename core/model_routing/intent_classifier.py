class IntentClassifier:

    def classify(

        self,

        user_input
    ):

        text = user_input.lower()

        if (

            "كود" in text

            or

            "برنامج" in text

            or

            "api" in text
        ):

            return "coding"

        if (

            "صورة" in text
        ):

            return "image"

        if (

            "شرح" in text
        ):

            return "reasoning"

        return "chat"