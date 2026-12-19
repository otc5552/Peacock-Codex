"""مخزن فهرس RAG واحد مصرّ على القرص بصيغة JSON.

المفهرِس والباحث بيشاركوا نفس الملف الافتراضي في PEACOCK_HOME،
فالفهرسة من نسخة والبحث من نسخة تانية بيشتغلوا على نفس البيانات.
"""
import json
import math
import os
import shutil
from collections import Counter
from datetime import datetime
from pathlib import Path

from core.rag.embedding_engine import cosine_tfidf


def default_index_path():
    home = Path(os.environ.get("PEACOCK_HOME") or Path.home() / ".peacock-codex").expanduser()
    return home / "rag" / "index.json"


class VectorStore:
    def __init__(self, path=None):
        self.path = Path(path).expanduser() if path else default_index_path()
        self.documents = []
        self.load()

    # ── حفظ وتحميل ──────────────────────────────────────────────────────────
    def load(self):
        self.documents = []
        if not self.path.is_file():
            return self.documents
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            docs = data.get("documents") if isinstance(data, dict) else None
            if not isinstance(docs, list):
                raise ValueError("index must contain documents list")
            self.documents = [doc for doc in docs if isinstance(doc, dict)]
        except Exception:
            try:
                backup = self.path.with_name(
                    f"index.corrupt-{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
                shutil.copyfile(self.path, backup)
            except OSError:
                pass
            self.documents = []
        return self.documents

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(
            json.dumps({"documents": self.documents}, ensure_ascii=False),
            encoding="utf-8",
        )
        os.replace(tmp, self.path)
        try:
            os.chmod(self.path, 0o600)
        except OSError:
            pass

    # ── كتابة ───────────────────────────────────────────────────────────────
    def add(self, doc_id, embedding, text, path="", root="", chunk=0):
        self.documents = [doc for doc in self.documents if doc.get("id") != doc_id]
        self.documents.append({
            "id": str(doc_id),
            "path": str(path or ""),
            "root": str(root or ""),
            "chunk": int(chunk or 0),
            "text": str(text or ""),
            "terms": dict(embedding or {}),
        })
        self.save()

    def replace_root(self, root, documents):
        """استبدال كل قطع جذر مشروع: إعادة فهرسة من غير تكرار أو يتامى."""
        root = str(root)
        kept = [doc for doc in self.documents if doc.get("root") != root]
        self.documents = kept + list(documents)
        self.save()
        return len(documents)

    def clear(self):
        self.documents = []
        self.save()

    # ── بحث ─────────────────────────────────────────────────────────────────
    def _idf(self):
        total = len(self.documents)
        frequencies = Counter()
        for doc in self.documents:
            for term in (doc.get("terms") or {}):
                frequencies[term] += 1
        return {
            term: math.log((total + 1) / (count + 1)) + 1.0
            for term, count in frequencies.items()
        }

    def search(self, embedding, limit=5):
        self.load()
        if not self.documents or not embedding:
            return []
        try:
            limit = int(limit)
        except (TypeError, ValueError):
            limit = 5
        limit = max(1, min(limit, 50))
        idf = self._idf()
        scored = []
        for doc in self.documents:
            score = cosine_tfidf(embedding, doc.get("terms") or {}, idf)
            if score > 0:
                scored.append((score, doc))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [
            {
                "id": doc.get("id", ""),
                "path": doc.get("path", ""),
                "chunk": doc.get("chunk", 0),
                "score": round(score, 6),
                "text": doc.get("text", ""),
            }
            for score, doc in scored[:limit]
        ]
