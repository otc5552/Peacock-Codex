class PromptCompiler:

    def compile(

        self,

        goal,

        context,

        memories
    ):

        prompt = f"""

Goal:
{goal}

Context:
{context}

Memories:
{memories}

Instructions:
- Generate production-grade code
- Use modular architecture
- Avoid syntax errors
- Add clean structure
"""

        return prompt