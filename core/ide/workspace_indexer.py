
import os

from core.ide.file_intelligence import FileIntelligence


class WorkspaceIndexer:

    def __init__(self):

        self.analyzer = FileIntelligence()

    def index(
        self,
        workspace="workspace"
    ):

        results = []

        for root, dirs, files in os.walk(workspace):

            for file in files:

                if file.endswith(".py"):

                    full = os.path.join(
                        root,
                        file
                    )

                    results.append(

                        self.analyzer.analyze_file(
                            full
                        )
                    )

        return results
