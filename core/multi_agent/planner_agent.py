
from core.multi_agent.base_agent import BaseAgent


class PlannerAgent(BaseAgent):

    def __init__(self):

        super().__init__(
            "Planner Agent"
        )

    def plan(
        self,
        user_input
    ):

        return [

            "Analyze Request",

            "Design Architecture",

            "Generate Code",

            "Validate",

            "Build Project"
        ]
