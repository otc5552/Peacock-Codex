import os

from core.ast_engine.symbol_extractor import SymbolExtractor


class DependencyMapper:

    def __init__(self):

        self.extractor = SymbolExtractor()

    def map_project(

        self,

        root="."
    ):

        graph = {}

        for path, dirs, files in os.walk(root):

            for file in files:

                if file.endswith(".py"):

                    full = os.path.join(
                        path,
                        file
                    )

                    try:

                        with open(

                            full,

                            "r",

                            encoding="utf-8"
                        ) as f:

                            code = f.read()

                        symbols = self.extractor.extract(
                            code
                        )

                        graph[full] = symbols

                    except:

                        pass

        return graph