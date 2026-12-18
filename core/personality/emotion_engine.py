
class EmotionEngine:

    def detect(
        self,
        user_input
    ):

        text = user_input.lower()

        if "تعبان" in text:

            return "support"

        if "حلو" in text:

            return "happy"

        if "مشكلة" in text:

            return "careful"

        return "normal"
