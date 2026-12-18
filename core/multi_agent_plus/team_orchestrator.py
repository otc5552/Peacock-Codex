from core.multi_agent_plus.collaboration_manager import CollaborationManager

from core.multi_agent_plus.reviewer_agent import ReviewerAgent

from core.multi_agent_plus.critic_agent import CriticAgent

from core.multi_agent_plus.tester_agent_plus import TesterAgentPlus


class TeamOrchestrator:

    def __init__(self):

        self.collab = CollaborationManager()

        self.reviewer = ReviewerAgent()

        self.critic = CriticAgent()

        self.tester = TesterAgentPlus()

    def process(

        self,

        code
    ):

        print("\n🤖 Team Started\n")

        review = self.reviewer.review(
            code
        )

        print("\n🪞 Review\n")

        print(review)

        critique = self.critic.critique(
            review
        )

        print("\n⚡ Critique\n")

        print(critique)

        test = self.tester.test(
            code
        )

        print("\n🧪 Tests\n")

        print(test)

        return {

            "review":
            review,

            "critique":
            critique,

            "test":
            test
        }