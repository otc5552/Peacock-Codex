import ast


class PatchValidator:

    def validate_python(

        self,

        code
    ):

        try:

            ast.parse(code)

            return {

                "valid": True
            }

        except Exception as e:

            return {

                "valid": False,

                "error": str(e)
            }