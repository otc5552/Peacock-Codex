
from core.rag.embedding_engine import EmbeddingEngine

from core.rag.vector_store import VectorStore


class RetrievalEngine:

    def __init__(self):

        self.embedder = EmbeddingEngine()

        self.store = VectorStore()

    def search(

        self,

        query
    ):

        embedding = self.embedder.embed(
            query
        )

        return self.store.search(
            embedding
        )
