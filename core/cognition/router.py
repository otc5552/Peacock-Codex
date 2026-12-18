class CognitiveRouter:

    def select_model(
        self,
        intent,
        attention
    ):

        return {

            "main_brain":
            "qwen2.5-coder:14b",

            "reasoning":
            "qwen2.5-coder:14b",

            "coding":
            "qwen2.5-coder:14b",

            "reflection":
            "qwen2.5-coder:14b"
        }