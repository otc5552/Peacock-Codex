from core.user_memory.user_profile import UserProfile

from core.user_memory.preference_learner import PreferenceLearner

from core.user_memory.behavior_tracker import BehaviorTracker

from core.user_memory.session_memory import SessionMemory

from core.user_memory.long_term_memory import LongTermMemory

from core.user_memory.personalization_engine import PersonalizationEngine


class CognitiveMemory:

    def __init__(self):

        self.profile = UserProfile()

        self.learner = PreferenceLearner()

        self.behavior = BehaviorTracker()

        self.session = SessionMemory()

        self.long_term = LongTermMemory()

        self.personalization = PersonalizationEngine()

    def process(

        self,

        user_input,

        response
    ):

        self.behavior.track(
            user_input
        )

        self.session.add(

            "user",

            user_input
        )

        profile = self.profile.get()

        updated = self.learner.learn(

            user_input,

            profile
        )

        self.long_term.save(
            updated
        )

        personalized = self.personalization.personalize(

            response,

            updated
        )

        self.session.add(

            "assistant",

            personalized
        )

        return personalized