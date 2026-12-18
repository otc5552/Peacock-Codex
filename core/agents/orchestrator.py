
from core.agents.roles import AGENT_ROLES


class AgentOrchestrator:

    def assign(
        self,
        task
    ):

        return {

            "planner":
            AGENT_ROLES["planner"],

            "coder":
            AGENT_ROLES["coder"],

            "reviewer":
            AGENT_ROLES["reviewer"]
        }
