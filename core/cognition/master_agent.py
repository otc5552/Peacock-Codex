
from core.cognition.auto_agent import AutoAgent

from core.cognition.builder import ProjectBuilder
from core.cognition.tester import AutoTester
from core.cognition.exporter import Exporter
from core.cognition.runner import CodeRunner

from core.parsers.code_parser import CodeParser
from core.validators.code_validator import CodeValidator

from core.tools.dependency_installer import DependencyInstaller
from core.tools.tool_router import ToolRouter

from core.agentic.reflection_engine import ReflectionEngine
from core.agentic.retry_engine import RetryEngine
from core.agentic.memory_engine import MemoryEngine
from core.agentic.workspace_brain import WorkspaceBrain
from core.agentic.tool_planner import ToolPlanner

from core.prompts.coding_prompt import STRICT_CODING_PROMPT


class MasterAgent:

    def __init__(self):

        self.agent = AutoAgent()

        self.builder = ProjectBuilder()

        self.tester = AutoTester()

        self.exporter = Exporter()

        self.runner = CodeRunner()

        self.parser = CodeParser()

        self.validator = CodeValidator()

        self.installer = DependencyInstaller()

        self.router = ToolRouter()

        self.reflection = ReflectionEngine()

        self.retry = RetryEngine()

        self.memory = MemoryEngine()

        self.workspace = WorkspaceBrain()

        self.tool_planner = ToolPlanner()

    def execute(
        self,
        user_input
    ):

        print("\\n🔥 Peacock Agentic Runtime\\n")

        # =========================
        # Memory
        # =========================

        self.memory.remember(
            {
                "user_input": user_input
            }
        )

        # =========================
        # Workspace Scan
        # =========================

        files = self.workspace.scan()

        print("\\n🧠 Workspace Files:")

        for file in files[:10]:

            print(file)

        # =========================
        # Tool Planning
        # =========================

        tools = self.tool_planner.select_tools(
            user_input
        )

        print("\\n🛠️ Tools:")

        print(tools)

        # =========================
        # Environment
        # =========================

        env = self.router.detect_environment(
            user_input
        )

        print(f"\\n🌍 Environment: {env}")

        # =========================
        # Prompt
        # =========================

        final_prompt = f"""
        {STRICT_CODING_PROMPT}

        Environment:
        {env}

        Tools:
        {tools}

        User Request:
        {user_input}
        """

        # =========================
        # Retry Loop
        # =========================

        max_attempts = 3

        attempt = 0

        while attempt < max_attempts:

            print(f"\\n🧠 Attempt: {attempt+1}")

            raw_response = self.agent.brain.executor.execute(
                final_prompt
            )

            code = self.parser.extract_code(
                raw_response
            )

            validation = self.validator.validate_python(
                code
            )

            if not validation["valid"]:

                print("\\n❌ Invalid Code")

                attempt += 1

                continue

            path = self.agent.files.save_code(
                "ultimate_app.py",
                code
            )

            print(f"\\n💾 Saved: {path}")

            result = self.runner.run_python(
                path
            )

            print("\\n🚀 Execution Result:")

            print(result)

            reflection = self.reflection.reflect(

                user_input,

                code,

                result
            )

            print("\\n🪞 Reflection:")

            print(reflection)

            if reflection["success"]:

                print("\\n✅ Success")

                break

            if self.retry.should_retry(
                reflection
            ):

                print("\\n🔁 Retrying...")

                attempt += 1

        # =========================
        # Build
        # =========================

        build_result = self.builder.build_python(
            path
        )

        print("\\n📦 Build Result:")

        print(build_result)

        # =========================
        # Export
        # =========================

        exported = self.exporter.export_project(
            path,
            "final_app.py"
        )

        print(f"\\n📤 Exported: {exported}")

        # =========================
        # Memory Recall
        # =========================

        print("\\n🧠 Memory:")

        print(self.memory.recall())

        print("\\n🔥 Runtime Completed")
