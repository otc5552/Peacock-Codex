import os

from core.semantic_ide.symbol_extractor import SymbolExtractor


class SemanticIndexer:

    def __init__(self):

        self.extractor = SymbolExtractor()

    def index(

        self,

        root="."
    ):

        index = {}

        for path, dirs, files in os.walk(root):

            for file in files:

                if file.endswith(".py"):

                    full = os.path.join(
                        path,
                        file
                    )

                    index[full] = self.extractor.extract(
                        full
                    )

        return index