"""أنماط الطلب: نفس الواجهة، والموديل هو المزود النشط."""
from core.prompts.modes import QWEN_MODES
from core.providers import llm


class QwenModes:

    def ask(self, mode, prompt):
        system_prompt = QWEN_MODES.get(mode, "")
        final_prompt = f"""
        {system_prompt}

        User Request:
        {prompt}
        """
        response = llm.generate(final_prompt) or ""
        return response.replace("```python", "").replace("```", "").strip()
