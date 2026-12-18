
class ContextWindow:

    def build(
        self,
        ranked_files,
        limit=5
    ):

        return ranked_files[:limit]
