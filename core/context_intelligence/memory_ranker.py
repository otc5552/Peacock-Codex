class MemoryRanker:

    def rank(

        self,

        memories
    ):

        return sorted(

            memories,

            key=len,

            reverse=True
        )