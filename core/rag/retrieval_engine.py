"""بحث في نفس فهرس RAG اللي ProjectMemory بيكتبه."""
from core.rag.embedding_engine import EmbeddingEngine
from core.rag.vector_store import VectorStore


class RetrievalEngine:
    def __init__(self, index_path=None, store=None):
        self.embedder = EmbeddingEngine()
        self.store = store or VectorStore(index_path)

    def search(self, query, limit=5):
        if not str(query or "").strip():
            return []
        return self.store.search(self.embedder.embed(query), limit=limit)
