
class ReflectionEngine:

    def reflect(
        self,
        user_goal,
        generated_code,
        execution_result
    ):

        problems = []

        if "error" in str(execution_result).lower():

            problems.append(
                "Runtime Error"
            )

        if len(generated_code) < 50:

            problems.append(
                "Code Too Small"
            )

        return {
            "success": len(problems) == 0,
            "problems": problems
        }
