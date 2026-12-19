from core.multi_agent.base_agent import BaseAgent


class BuildAgent(BaseAgent):
    def __init__(self):
        super().__init__("Build Agent")

    def build(self, project):
        # مفيش نظام بناء حقيقي هنا، فمش هنقول success
        return {"status": "not_built", "project": project,
                "note": "خطوة تجريبية: لم يتم بناء أي شيء"}
