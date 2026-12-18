
class CriticAgent:

    def critique(
        self,
        code
    ):

        feedback = []

        if "eval(" in code:

            feedback.append(
                "Avoid eval() for security"
            )

        if len(code) < 50:

            feedback.append(
                "Code too small"
            )

        if "except:" in code:

            feedback.append(
                "Use specific exceptions"
            )

        return feedback
