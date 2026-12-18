class ContextRanker:

    def rank(

        self,

        chunks
    ):

        return sorted(

            chunks,

            key=len,

            reverse=True
        )