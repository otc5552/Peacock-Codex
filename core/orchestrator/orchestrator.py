from core.orchestrator.planner import Planner
from core.orchestrator.executor import Executor
from core.orchestrator.reflector import Reflector


class Orchestrator:

    def __init__(self, use_advanced_layers=True):

        self.planner = Planner()
        self.executor = Executor(use_advanced_layers=use_advanced_layers)
        self.reflector = Reflector()
        self.use_advanced_layers = use_advanced_layers
        
        print(f"🦚 Orchestrator: {'✅ الطبقات المتقدمة مفعلة' if use_advanced_layers else '⚠️ بدون طبقات متقدمة'}")

    def run(self, goal):

        print(f"🎯 الهدف: {goal}")

        plan = self.planner.create_plan(goal)

        for step in plan:

            result = self.executor.execute_step(step)

            self.reflector.reflect(result)