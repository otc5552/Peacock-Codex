from core.code_generation.prompt_compiler import PromptCompiler

from core.code_generation.code_planner import CodePlanner

from core.code_generation.semantic_refactor import SemanticRefactor

from core.code_generation.self_healing_engine import SelfHealingEngine

from core.code_generation.code_patch_generator import CodePatchGenerator


class GenerationOrchestrator:

    def __init__(self):

        self.compiler = PromptCompiler()

        self.planner = CodePlanner()

        self.refactor = SemanticRefactor()

        self.healer = SelfHealingEngine()

        self.patch = CodePatchGenerator()

    def generate(

        self,

        goal,

        context,

        memories,

        generated_code
    ):

        prompt = self.compiler.compile(

            goal,

            context,

            memories
        )

        plan = self.planner.plan(
            goal
        )

        refactored = self.refactor.refactor(
            generated_code
        )

        healed = self.healer.heal(
            refactored
        )

        patch = self.patch.generate(

            generated_code,

            healed["code"]
        )

        return {

            "prompt":
            prompt,

            "plan":
            plan,

            "code":
            healed["code"],

            "patch":
            patch
        }