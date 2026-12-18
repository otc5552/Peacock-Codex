class StructureAnalyzer:

    def analyze(

        self,

        index
    ):

        stats = {

            "files": len(index),

            "functions": 0,

            "classes": 0
        }

        for file, data in index.items():

            stats["functions"] += len(
                data["functions"]
            )

            stats["classes"] += len(
                data["classes"]
            )

        return stats