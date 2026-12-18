from core.ide_intelligence.import_analyzer import ImportAnalyzer


class DependencyResolver:

    def __init__(self):

        self.analyzer = ImportAnalyzer()

    def resolve(

        self,

        files
    ):

        graph = {}

        for file in files:

            graph[file] = self.analyzer.analyze(
                file
            )

        return graph