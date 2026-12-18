from core.models.qwen import ask_qwen


class CognitiveExecutor:

    def execute(self, prompt):

        return ask_qwen(prompt)