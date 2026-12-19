"""ترتيب ملفات بصلة السؤال بمسارها ومحتواها، من غير انحياز لاسم main."""
from core.rag.embedding_engine import tokenize


class ContextRanker:
    def rank(self, user_input, files):
        query_terms = set(tokenize(user_input))
        ranked = []
        for file in files or []:
            if isinstance(file, dict):
                path = str(file.get("path") or "")
                content = str(file.get("content") or "")
                label = path
            else:
                path = str(file)
                content = ""
                label = file
            path_terms = set(tokenize(path))
            content_terms = set(tokenize(content))
            score = 3 * len(query_terms & path_terms) + len(query_terms & content_terms)
            ranked.append((label, score))
        ranked.sort(key=lambda item: item[1], reverse=True)
        return ranked
