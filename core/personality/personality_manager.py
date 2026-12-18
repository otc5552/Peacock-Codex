
from core.personality.tone_engine import ToneEngine

from core.personality.emotion_engine import EmotionEngine

from core.personality.humor_engine import HumorEngine

from core.personality.style_engine import StyleEngine


class PersonalityManager:

    def __init__(self):

        self.tone = ToneEngine()

        self.emotion = EmotionEngine()

        self.humor = HumorEngine()

        self.style = StyleEngine()

    def humanize(
        self,
        user_input,
        response
    ):

        emotion = self.emotion.detect(
            user_input
        )

        response = self.style.rewrite(
            response
        )

        response = self.humor.add_humor(
            response
        )

        if emotion == "support":

            response += (
                "\n\n❤️ متقلقش يا صاحبي "
                "كله هيبقى تمام"
            )

        elif emotion == "happy":

            response += (
                "\n\n🔥 واضح إنك مبسوط 😄"
            )

        response = self.tone.apply(
            response,
            "friendly"
        )

        return response
