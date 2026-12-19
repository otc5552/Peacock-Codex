"""ترتيب بالصلة بالسؤال، مش بطول النص."""
from core.rag.embedding_engine import tokenize


class ContextRanker:
    def rank(self, chunks, query=""):
        items = list(chunks or [])
        if items and isinstance(items[0], dict) and "score" in items[0]:
            return sorted(items, key=lambda item: item.get("score", 0), reverse=True)
        query_terms = set(tokenize(query))
        if not query_terms:
            return items
        return sorted(
            items,
            key=lambda chunk: len(query_terms & set(tokenize(chunk))),
            reverse=True,
        )
