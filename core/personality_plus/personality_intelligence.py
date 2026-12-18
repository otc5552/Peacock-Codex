from core.personality_plus.emotion_detector import EmotionDetector

from core.personality_plus.mood_tracker import MoodTracker

from core.personality_plus.tone_adapter import ToneAdapter

from core.personality_plus.motivation_engine import MotivationEngine

from core.personality_plus.humor_engine_plus import HumorEnginePlus

from core.personality_plus.emoji_engine import EmojiEngine

from core.personality_plus.personality_memory import PersonalityMemory


class PersonalityIntelligence:

    def __init__(self):

        self.emotion = EmotionDetector()

        self.mood = MoodTracker()

        self.tone = ToneAdapter()

        self.motivation = MotivationEngine()

        self.humor = HumorEnginePlus()

        self.emoji = EmojiEngine()

        self.memory = PersonalityMemory()

    def enhance(

        self,

        user_input,

        response
    ):

        emotion = self.emotion.detect(
            user_input
        )

        self.mood.update(
            emotion
        )

        response = self.tone.adapt(

            response,

            emotion
        )

        response = self.motivation.motivate(
            response
        )

        response = self.humor.add_humor(
            response
        )

        response = self.emoji.inject(
            response
        )

        return response