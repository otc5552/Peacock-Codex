"""تمثيل معجمي خفيف (TF) من غير أي اعتماديات خارجية.

ده مش embeddings دلالية: بيشتغل على تطابق الكلمات وأجزائها، وده
مناسب لفهرسة كود ومستندات محليًا من غير تنزيل نماذج أو مكتبات ثقيلة.
"""
import math
import re
from collections import Counter

_TOKEN = re.compile(r"[0-9a-zA-Z_\u0600-\u06FF]+")
_CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")


def _normalize(token):
    token = token.lower()
    for src, dst in (("إ", "ا"), ("أ", "ا"), ("آ", "ا"), ("ى", "ي"), ("ة", "ه")):
        token = token.replace(src, dst)
    token = re.sub(r"[\u064b-\u0652\u0640]", "", token)
    if token.startswith("ال") and len(token) > 4:
        token = token[2:]
    return token


def tokenize(text):
    tokens = []
    for raw in _TOKEN.findall(str(text or "")):
        lowered = _normalize(raw)
        tokens.append(lowered)
        # سوابق عربية ملتصقة: بالبرمجة/والذكاء/للبرمجة
        for prefix in ("بال", "وال", "لل", "ب", "و", "ل", "ف"):
            if lowered.startswith(prefix) and len(lowered) - len(prefix) >= 3:
                tokens.append(_normalize(lowered[len(prefix):]))
                break
        for part in lowered.split("_"):
            if part and part != lowered:
                tokens.append(part)
        for part in _CAMEL.split(raw):
            part = _normalize(part)
            if part and part != lowered:
                tokens.append(part)
    return tokens


def term_frequencies(text):
    counts = Counter(tokenize(text))
    total = sum(counts.values()) or 1
    return {term: count / total for term, count in counts.items()}


def cosine_tfidf(query_terms, doc_terms, idf):
    if not query_terms or not doc_terms:
        return 0.0
    dot = 0.0
    query_norm = 0.0
    doc_norm = 0.0
    for term, tf in query_terms.items():
        weight = tf * idf.get(term, 0.0)
        query_norm += weight * weight
        if term in doc_terms:
            dot += weight * doc_terms[term] * idf.get(term, 0.0)
    for term, tf in doc_terms.items():
        weight = tf * idf.get(term, 0.0)
        doc_norm += weight * weight
    if not dot or not query_norm or not doc_norm:
        return 0.0
    return dot / (math.sqrt(query_norm) * math.sqrt(doc_norm))


class EmbeddingEngine:
    """واجهة متوافقة مع القديمة: embed بيرجع قاموس TF بدل متجه كثيف."""

    def embed(self, text):
        if isinstance(text, (list, tuple)):
            return [term_frequencies(item) for item in text]
        return term_frequencies(text)
