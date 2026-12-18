
from core.critics.critic_agent import CriticAgent

from core.critics.improvement_agent import ImprovementAgent


class SelfImprovingLoop:

    def __init__(self):

        self.critic = CriticAgent()

        self.improver = ImprovementAgent()

    def run(
        self,
        code
    ):

        print("\\n🪞 Starting Self Critique Loop\\n")

        for i in range(3):

            print(f"\\n🔁 Iteration: {i+1}")

            feedback = self.critic.critique(
                code
            )

            print("\\n📋 Feedback:")

            print(feedback)

            if not feedback:

                print("\\n✅ Code Approved")

                break

            code = self.improver.improve(

                code,

                feedback
            )

        return code
