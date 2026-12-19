"""استرجاع ملفات بصلة السؤال، ونتائج صفرية الصلة بتترفض."""
from core.rag.embedding_engine import tokenize


class RetrievalEngine:
    def retrieve(self, user_input, indexed_files, limit=5):
        query_terms = set(tokenize(user_input))
        if not query_terms:
            return []
        scored = []
        for item in indexed_files or []:
            if not isinstance(item, dict):
                continue
            path_terms = set(tokenize(item.get("path") or ""))
            content_terms = set(tokenize(item.get("content") or ""))
            score = 3 * len(query_terms & path_terms) + len(query_terms & content_terms)
            if score > 0:
                scored.append((score, item))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [item for _score, item in scored[:max(1, int(limit or 5))]]
