from core.cognition.system import PeacockCognition

from core.cognition.file_manager import FileManager
from core.cognition.runner import CodeRunner
from core.cognition.self_corrector import SelfCorrector


class AutoAgent:

    def __init__(self):

        self.brain = PeacockCognition()

        self.files = FileManager()

        self.runner = CodeRunner()

        self.corrector = SelfCorrector()

    def run(
        self,
        user_input
    ):

        response = self.brain.executor.execute(
            user_input
        )

        print("\n🧠 Generated Code:\n")
        print(response)

        # =====================
        # Save
        # =====================

        path = self.files.save_code(
            "generated_app.py",
            response
        )

        print(f"\n💾 Saved: {path}")

        # =====================
        # Run
        # =====================

        result = self.runner.run_python(path)

        print("\n🚀 Execution Result:")
        print(result)

        # =====================
        # Self Correction
        # =====================

        if not result["success"]:

            print("\n🛠️ محاولة إصلاح الخطأ...")

            fixed_code = self.corrector.fix_code(
                response,
                result["stderr"]
            )

            fixed_path = self.files.save_code(
                "generated_app_fixed.py",
                fixed_code
            )

            print(f"\n✅ Fixed File: {fixed_path}")