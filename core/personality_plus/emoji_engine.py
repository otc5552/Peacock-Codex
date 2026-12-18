class EmojiEngine:

    def inject(

        self,

        text
    ):

        emojis = [

            "😄🔥",

            "🚀",

            "💀",

            "🧠",

            "⚡"
        ]

        import random

        return (

            random.choice(emojis)

            + " "

            + text
        )