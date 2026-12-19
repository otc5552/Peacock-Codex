"""غلاف توافق فوق مخزن core.rag، من غير FAISS."""
from core.rag.embedding_engine import term_frequencies
from core.rag.vector_store import VectorStore as _VectorStore


class VectorStore:
    def __init__(self, path=None):
        self._store = _VectorStore(path)
        self.texts = []

    def build(self, embeddings, texts):
        self.texts = list(texts or [])
        documents = []
        for index, text in enumerate(self.texts):
            terms = {}
            if embeddings and index < len(embeddings) and isinstance(embeddings[index], dict):
                terms = embeddings[index]
            else:
                terms = term_frequencies(text)
            documents.append({
                "id": f"rag-real::{index}", "path": "", "root": "rag-real",
                "chunk": index, "text": str(text), "terms": terms,
            })
        self._store.replace_root("rag-real", documents)

    def search(self, embedding, k=5):
        if not self.texts and not self._store.documents:
            return []
        return [item["text"] for item in self._store.search(embedding, limit=k)]
