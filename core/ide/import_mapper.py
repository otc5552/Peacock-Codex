
class ImportMapper:

    def map_imports(
        self,
        indexed_files
    ):

        mapping = {}

        for item in indexed_files:

            mapping[
                item["path"]
            ] = item.get(
                "imports",
                []
            )

        return mapping
