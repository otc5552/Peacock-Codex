
from core.tool_reasoning.tool_registry import ToolRegistry

from core.tool_reasoning.tool_selector import ToolSelector

from core.tool_reasoning.risk_analyzer import RiskAnalyzer

from core.tool_reasoning.execution_planner import ExecutionPlanner


class ToolReasoner:

    def __init__(self):

        self.registry = ToolRegistry()

        self.selector = ToolSelector()

        self.risk = RiskAnalyzer()

        self.planner = ExecutionPlanner()

    def reason(
        self,
        user_input
    ):

        print("\\n🧠 Tool Reasoning\\n")

        tools = self.selector.select(
            user_input
        )

        print("\\n🛠️ Selected Tools:")

        print(tools)

        risks = self.risk.analyze(
            tools
        )

        print("\\n⚠️ Risks:")

        print(risks)

        plan = self.planner.build_plan(
            tools
        )

        print("\\n📋 Execution Plan:")

        print(plan)

        return {

            "tools": tools,

            "risks": risks,

            "plan": plan
        }
