
import os
import ast


class FileIntelligence:

    def analyze_file(
        self,
        path
    ):

        try:

            with open(
                path,
                "r",
                encoding="utf-8"
            ) as f:

                content = f.read()

            tree = ast.parse(content)

            imports = []

            functions = []

            classes = []

            for node in ast.walk(tree):

                if isinstance(node, ast.Import):

                    for n in node.names:

                        imports.append(n.name)

                elif isinstance(node, ast.ImportFrom):

                    imports.append(node.module)

                elif isinstance(node, ast.FunctionDef):

                    functions.append(node.name)

                elif isinstance(node, ast.ClassDef):

                    classes.append(node.name)

            return {

                "path": path,

                "imports": imports,

                "functions": functions,

                "classes": classes
            }

        except Exception as e:

            return {

                "path": path,

                "error": str(e)
            }
