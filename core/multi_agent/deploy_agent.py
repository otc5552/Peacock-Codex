from core.multi_agent.base_agent import BaseAgent


class DeployAgent(BaseAgent):
    def __init__(self):
        super().__init__("Deploy Agent")

    def deploy(self, project):
        return {"status": "not_deployed", "project": project,
                "note": "خطوة تجريبية: لم يتم نشر أي شيء"}
