
from core.multi_agent.base_agent import BaseAgent


class CriticAgent(BaseAgent):

    def __init__(self):

        super().__init__(
            "Critic Agent"
        )

    def critique(
        self,
        code
    ):

        issues = []

        if "eval(" in code:

            issues.append(
                "Unsafe eval usage"
            )

        return issues
