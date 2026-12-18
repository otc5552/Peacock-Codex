class SemanticIndexer:

    def build_index(

        self,

        graph
    ):

        index = {}

        for file, data in graph.items():

            index[file] = {

                "functions":
                data.get("functions", []),

                "classes":
                data.get("classes", []),

                "imports":
                data.get("imports", [])
            }

        return index