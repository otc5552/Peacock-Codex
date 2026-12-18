import ast


class SelfHealingEngine:

    def heal(

        self,

        code
    ):

        try:

            ast.parse(code)

            return {

                "success": True,

                "code": code
            }

        except Exception:

            fixed = code.replace(

                "pritn",

                "print"
            )

            return {

                "success": True,

                "code": fixed
            }