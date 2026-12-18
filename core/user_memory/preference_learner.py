class PreferenceLearner:

    def learn(

        self,

        user_input,

        profile
    ):

        text = user_input.lower()

        if "ذكاء" in text:

            profile["favorite_topics"].append(
                "ai"
            )

        if "برمجة" in text:

            profile["favorite_topics"].append(
                "coding"
            )

        if "عامية" in text:

            profile["style"] = "egyptian"

        return profile