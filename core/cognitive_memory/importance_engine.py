class ImportanceEngine:

    IMPORTANT = [

        "مشروع",

        "ذكاء",

        "برمجة",

        "مهم",

        "عاوز",

        "هدف"
    ]

    def score(

        self,

        text
    ):

        score = 0

        lower = text.lower()

        for word in self.IMPORTANT:

            if word in lower:

                score += 1

        return score