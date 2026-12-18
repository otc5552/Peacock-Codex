
from core.multi_agent.base_agent import BaseAgent


class CoderAgent(BaseAgent):

    def __init__(self):

        super().__init__(
            "Coder Agent"
        )

    def generate(
        self,
        task
    ):

        return f"# Generated Code\\n# {task}"
