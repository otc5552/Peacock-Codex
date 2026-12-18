
import ast


class CodeValidator:

    def validate_python(
        self,
        code
    ):

        try:

            ast.parse(code)

            return {
                "valid": True,
                "error": None
            }

        except Exception as e:

            return {
                "valid": False,
                "error": str(e)
            }
