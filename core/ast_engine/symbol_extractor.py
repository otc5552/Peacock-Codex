import ast


class SymbolExtractor(ast.NodeVisitor):

    def __init__(self):

        self.functions = []

        self.classes = []

        self.imports = []

    def visit_FunctionDef(

        self,

        node
    ):

        self.functions.append(
            node.name
        )

        self.generic_visit(node)

    def visit_ClassDef(

        self,

        node
    ):

        self.classes.append(
            node.name
        )

        self.generic_visit(node)

    def visit_Import(

        self,

        node
    ):

        for name in node.names:

            self.imports.append(
                name.name
            )

    def extract(

        self,

        code
    ):

        tree = ast.parse(code)

        self.visit(tree)

        return {

            "functions":
            self.functions,

            "classes":
            self.classes,

            "imports":
            self.imports
        }