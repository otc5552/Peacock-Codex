
from core.actions.action_engine import ActionEngine

from core.actions.action_executor import ActionExecutor

from core.actions.action_memory import ActionMemory

from core.actions.action_reflector import ActionReflector


class ActionLoop:

    def __init__(self):

        self.engine = ActionEngine()

        self.executor = ActionExecutor()

        self.memory = ActionMemory()

        self.reflector = ActionReflector()

    def run(
        self,
        runtime_state
    ):

        print("\\n🔥 Autonomous Action Loop\\n")

        for _ in range(5):

            action = self.engine.decide_next_action(
                runtime_state
            )

            self.memory.remember(
                action
            )

            result = self.executor.execute(
                action
            )

            reflection = self.reflector.analyze(
                result
            )

            print("\\n🪞 Reflection:")

            print(reflection)

            if not reflection["retry"]:

                break

        print("\\n🧠 Action Memory:")

        print(self.memory.recall())
