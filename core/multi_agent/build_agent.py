
from core.multi_agent.base_agent import BaseAgent


class BuildAgent(BaseAgent):

    def __init__(self):

        super().__init__(
            "Build Agent"
        )

    def build(
        self,
        project
    ):

        return {

            "status": "success",

            "project": project
        }
