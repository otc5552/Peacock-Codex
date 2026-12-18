
class DependencyGraph:

    def analyze(
        self,
        files
    ):

        graph = {}

        for file in files:

            graph[file] = []

        return graph
