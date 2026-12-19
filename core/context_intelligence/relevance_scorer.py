"""درجة صلة بتطابق كلمات كاملة، مش أجزاء كلمات."""
from core.rag.embedding_engine import tokenize


class RelevanceScorer:
    def score(self, query, chunk):
        query_terms = set(tokenize(query))
        chunk_terms = set(tokenize(chunk))
        return len(query_terms & chunk_terms)
