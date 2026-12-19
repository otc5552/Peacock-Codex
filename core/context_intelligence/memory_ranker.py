from core.context_intelligence.relevance_scorer import RelevanceScorer


class MemoryRanker:
    def rank(self, memories, query=""):
        items = list(memories or [])
        if not str(query or "").strip():
            return items
        scorer = RelevanceScorer()
        scored = [(scorer.score(query, item), item) for item in items]
        scored = [pair for pair in scored if pair[0] > 0]
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [item for _score, item in scored]
