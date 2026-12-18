class IntentEngine:

    def detect(self, user_input):

        text = user_input.lower()

        if "موقع" in text:
            return "website"

        if "لعبة" in text:
            return "game"

        if "تطبيق" in text:
            return "app"

        if "كود" in text or "بايثون" in text:
            return "coding"

        return "chat"