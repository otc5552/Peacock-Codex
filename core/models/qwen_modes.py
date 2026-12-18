
from core.models.ollama_client import OllamaClient

from core.prompts.modes import QWEN_MODES


client = OllamaClient()


class QwenModes:

    def ask(
        self,
        mode,
        prompt
    ):

        system_prompt = QWEN_MODES.get(
            mode,
            ""
        )

        final_prompt = f"""
        {system_prompt}

        User Request:
        {prompt}
        """

        response = client.generate(

            "qwen2.5-coder:14b",

            final_prompt
        )

        response = response.replace(
            "```python",
            ""
        )

        response = response.replace(
            "```",
            ""
        )

        return response.strip()
