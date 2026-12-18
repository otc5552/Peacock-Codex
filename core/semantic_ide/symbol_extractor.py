import ast


class SymbolExtractor:

    def extract(

        self,

        file
    ):

        symbols = []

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

                    ast.FunctionDef
                ):

                    symbols.append({

                        "type": "function",

                        "name": node.name
                    })

                elif isinstance(

                    node,

                    ast.ClassDef
                ):

                    symbols.append({

                        "type": "class",

                        "name": node.name
                    })

        except:

            pass

        return symbols