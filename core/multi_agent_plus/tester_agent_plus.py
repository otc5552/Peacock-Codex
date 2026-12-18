import ast


class TesterAgentPlus:

    def test(

        self,

        code
    ):

        try:

            ast.parse(code)

            return {

                "success": True
            }

        except Exception as e:

            return {

                "success": False,

                "error": str(e)
            }