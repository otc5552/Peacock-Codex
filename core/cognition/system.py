from core.intelligence.intent_engine import IntentEngine
from core.intelligence.attention import AttentionGateway
from core.intelligence.translator import Translator
from core.intelligence.prompt_builder import PromptBuilder

from core.cognition.reasoning import ReasoningEngine
from core.cognition.planning import PlanningEngine
from core.cognition.reflection import ReflectionEngine
from core.cognition.router import CognitiveRouter
from core.cognition.executor import CognitiveExecutor


class PeacockCognition:

    def __init__(self):

        self.intent = IntentEngine()

        self.attention = AttentionGateway()

        self.translator = Translator()

        self.builder = PromptBuilder()

        self.reasoning = ReasoningEngine()

        self.planning = PlanningEngine()

        self.reflection = ReflectionEngine()

        self.router = CognitiveRouter()

        self.executor = CognitiveExecutor()

    def run(self, user_input):

        print("\n🎯 User Input:")
        print(user_input)

        # =====================
        # Intent
        # =====================

        intent = self.intent.detect(user_input)

        print("\n🧠 Intent:")
        print(intent)

        # =====================
        # Attention
        # =====================

        attention = self.attention.analyze(
            user_input
        )

        print("\n👁️ Attention:")
        print(attention)

        # =====================
        # Reasoning
        # =====================

        reasoning = self.reasoning.think(
            user_input
        )

        print("\n💭 Reasoning:")
        print(reasoning)

        # =====================
        # Planning
        # =====================

        plan = self.planning.create_plan(
            intent
        )

        print("\n📋 Plan:")
        print(plan)

        # =====================
        # Routing
        # =====================

        models = self.router.select_model(
            intent,
            attention
        )

        print("\n🤖 Models:")
        print(models)

        # =====================
        # Translation
        # =====================

        translated = self.translator.translate_for_coder(
            user_input
        )

        print("\n🌍 Translation:")
        print(translated)

        # =====================
        # Prompt Building
        # =====================

        final_prompt = self.builder.build_coding_prompt(
            translated,
            attention
        )

        print("\n⚡ Final Prompt:")
        print(final_prompt)

        # =====================
        # Execution
        # =====================

        response = self.executor.execute(
            final_prompt
        )

        print("\n🚀 Execution Result:")
        print(response)

        # =====================
        # Reflection
        # =====================

        reflection = self.reflection.review(
            response
        )

        print("\n🪞 Reflection:")
        print(reflection)