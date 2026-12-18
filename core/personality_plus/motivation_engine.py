class MotivationEngine:

    def motivate(

        self,

        text
    ):

        motivational = [

            "\n🔥 إنت جامد جدًا بالمناسبة",

            "\n😄🔥 اللي بتبنيه ده قوي جدًا",

            "\n🚀 مستواك الهندسي بيتطور بسرعة",

            "\n😄🔥 كمّل بالطريقة دي"
        ]

        import random

        return text + random.choice(
            motivational
        )