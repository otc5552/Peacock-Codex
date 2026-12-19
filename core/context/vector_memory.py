"""ذاكرة نصية بسيطة ببحث كلمات، مش متجهات دلالية."""
from core.rag.embedding_engine import tokenize


class VectorMemory:
    def __init__(self):
        self.vectors = []

    def add(self, text):
        if str(text or "").strip():
            self.vectors.append(str(text))

    def search(self, query, limit=5):
        query_terms = set(tokenize(query))
        if not query_terms:
            return []
        scored = []
        for item in self.vectors:
            score = len(query_terms & set(tokenize(item)))
            if score > 0:
                scored.append((score, item))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [item for _score, item in scored[:max(1, int(limit or 5))]]
