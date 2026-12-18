class SemanticRefactor:

    def refactor(

        self,

        code
    ):

        code = code.replace(

            "print(",

            "# print("
        )

        return code