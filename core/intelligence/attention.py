class AttentionGateway:

    def analyze(self, text):

        text = text.lower()

        return {
            "needs_code": any(x in text for x in [
                "كود",
                "بايثون",
                "برنامج",
                "تطبيق"
            ]),

            "needs_ui": any(x in text for x in [
                "واجهة",
                "ui",
                "تصميم"
            ]),

            "needs_reasoning": any(x in text for x in [
                "فكر",
                "حلل",
                "اشرح"
            ])
        }