class SemanticSearch:

    def search(

        self,

        store,

        embedder,

        query
    ):

        embedding = embedder.embed(
            [query]
        )[0]

        return store.search(
            embedding
        )