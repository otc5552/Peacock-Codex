
class RiskAnalyzer:

    def analyze(
        self,
        tools
    ):

        risks = []

        dangerous = [

            "terminal"
        ]

        for tool in tools:

            if tool in dangerous:

                risks.append(
                    f"Risky Tool: {tool}"
                )

        return risks
