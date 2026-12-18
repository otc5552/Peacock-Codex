
class RetrievalEngine:

    def retrieve(
        self,
        user_input,
        indexed_files
    ):

        results = []

        for item in indexed_files:

            path = item["path"]

            if "main" in path:

                results.append(item)

        return results
