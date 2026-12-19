class SemanticSearch:
    """بحث معجمي TF-IDF (الاسم تاريخي)."""

    def search(self, store, embedder, query, limit=5):
        return store.search(embedder.embed(query), k=limit)
