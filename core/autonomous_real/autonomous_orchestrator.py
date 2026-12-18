from core.autonomous_real.goal_manager import GoalManager

from core.autonomous_real.planner_engine import PlannerEngine

from core.autonomous_real.execution_engine import ExecutionEngine

from core.autonomous_real.observation_engine import ObservationEngine

from core.autonomous_real.critique_engine import CritiqueEngine

from core.autonomous_real.retry_controller import RetryController


class AutonomousOrchestrator:

    def __init__(self):

        self.goal_manager = GoalManager()

        self.planner = PlannerEngine()

        self.execution = ExecutionEngine()

        self.observer = ObservationEngine()

        self.critique_engine = CritiqueEngine()

        self.retry_controller = RetryController()

    def run(

        self,

        runtime,

        user_input,

        max_loops=5
    ):

        print("\n🤖 Autonomous Runtime Started\n")

        goal = self.goal_manager.create_goal(
            user_input
        )

        plan = self.planner.plan(
            goal
        )

        print("\n📋 Plan:\n")

        print(plan)

        history = []

        for i in range(max_loops):

            print(

                f"\n🔁 Loop {i+1}\n"
            )

            result = self.execution.execute(

                runtime,

                user_input
            )

            history.append(result)

            observation = self.observer.observe(
                result
            )

            print("\n👀 Observation:\n")

            print(observation)

            critique = self.critique_engine.critique(
                observation
            )

            print("\n🪞 Critique:\n")

            print(critique)

            retry = self.retry_controller.should_retry(
                critique
            )

            if not retry:

                print(

                    "\n✅ Autonomous Goal Completed\n"
                )

                break

        return history