
from core.multi_agent.base_agent import BaseAgent


class RefactorAgent(BaseAgent):

    def __init__(self):

        super().__init__(
            "Refactor Agent"
        )

    def improve(
        self,
        code
    ):

        return code + "\\n# Refactored"
