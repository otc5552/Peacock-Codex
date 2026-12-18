import ast


class ImportAnalyzer:

    def analyze(

        self,

        file
    ):

        imports = []

        try:

            with open(

                file,

                "r",

                encoding="utf-8"
            ) as f:

                tree = ast.parse(
                    f.read()
                )

            for node in ast.walk(tree):

                if isinstance(

                    node,

                    ast.Import
                ):

                    for name in node.names:

                        imports.append(
                            name.name
                        )

        except:

            pass

        return imports