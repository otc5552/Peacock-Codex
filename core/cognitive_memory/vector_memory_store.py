"""ذاكرة متجهات معجمية في الذاكرة، وحفظ JSON بدل pickle."""
import json
import math
from collections import Counter
from pathlib import Path

from core.rag.embedding_engine import cosine_tfidf


class VectorMemoryStore:
    def __init__(self):
        self.memories = []
        self.embeddings = []

    def add(self, embedding, memory):
        self.embeddings.append(dict(embedding or {}))
        self.memories.append(memory)

    def search(self, embedding, k=5):
        if not self.memories or not embedding:
            return []
        total = len(self.memories)
        frequencies = Counter()
        for terms in self.embeddings:
            for term in terms:
                frequencies[term] += 1
        idf = {term: math.log((total + 1) / (count + 1)) + 1.0
               for term, count in frequencies.items()}
        scored = []
        for terms, memory in zip(self.embeddings, self.memories):
            score = cosine_tfidf(embedding, terms, idf)
            if score > 0:
                scored.append((score, memory))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [memory for _score, memory in scored[:max(1, int(k or 5))]]

    def save(self, path="memory_store.json"):
        Path(path).write_text(
            json.dumps({"memories": self.memories, "embeddings": self.embeddings},
                       ensure_ascii=False),
            encoding="utf-8",
        )

    def load(self, path="memory_store.json"):
        target = Path(path)
        if not target.is_file():
            return
        data = json.loads(target.read_text(encoding="utf-8"))
        self.memories = data.get("memories") or []
        self.embeddings = data.get("embeddings") or []
