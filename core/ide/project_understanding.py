
class ProjectUnderstanding:

    def summarize(
        self,
        indexed_files
    ):

        total_files = len(indexed_files)

        total_functions = 0

        total_classes = 0

        for item in indexed_files:

            total_functions += len(
                item.get(
                    "functions",
                    []
                )
            )

            total_classes += len(
                item.get(
                    "classes",
                    []
                )
            )

        return {

            "files":
            total_files,

            "functions":
            total_functions,

            "classes":
            total_classes
        }
