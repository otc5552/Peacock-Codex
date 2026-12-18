
class ToneEngine:

    def apply(
        self,
        text,
        tone="friendly"
    ):

        if tone == "friendly":

            text += "\n\n😄🔥"

        elif tone == "professional":

            text += "\n\n✅"

        elif tone == "motivational":

            text += "\n\n🚀🔥"

        return text
