
from core.multi_agent.base_agent import BaseAgent


class SecurityAgent(BaseAgent):

    def __init__(self):

        super().__init__(
            "Security Agent"
        )

    def scan(
        self,
        code
    ):

        warnings = []

        if "os.system" in code:

            warnings.append(
                "Potential dangerous command"
            )

        return warnings
