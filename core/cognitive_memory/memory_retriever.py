class MemoryRetriever:

    def retrieve(

        self,

        store,

        embedding
    ):

        return store.search(
            embedding
        )