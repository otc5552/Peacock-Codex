class EmotionDetector:

    def detect(

        self,

        text
    ):

        text = text.lower()

        if (

            "زعلان" in text

            or

            "محبط" in text

            or

            "تعبان" in text
        ):

            return "sad"

        if (

            "مبسوط" in text

            or

            "فرحان" in text
        ):

            return "happy"

        if (

            "متوتر" in text

            or

            "خايف" in text
        ):

            return "anxious"

        return "neutral"