
import os


class FileGraph:

    def build(
        self,
        workspace="workspace"
    ):

        graph = {}

        for root, dirs, files in os.walk(workspace):

            for file in files:

                path = os.path.join(root, file)

                graph[path] = []

        return graph
