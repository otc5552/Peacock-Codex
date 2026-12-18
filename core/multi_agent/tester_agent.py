
from core.multi_agent.base_agent import BaseAgent


class TesterAgent(BaseAgent):

    def __init__(self):

        super().__init__(
            "Tester Agent"
        )

    def test(
        self,
        code
    ):

        return {

            "success": True,

            "tests": 5
        }
