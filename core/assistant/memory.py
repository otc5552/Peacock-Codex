"""
ذاكرة محلية دائمة: حقائق عن المستخدم، تفضيلاته، مشاريعه، وطلباته السابقة.
الاسترجاع بيحصل تلقائيًا بالكلمات المفتاحية مع تطبيع للعربي، ومع أولوية للأحدث.
"""
import re
import time

from . import store

ARABIC_DIACRITICS = re.compile(r"[\u064B-\u0652\u0670\u0640]")
NON_WORD = re.compile(r"[^\w\u0600-\u06FF]+")


def normalize(text):
    text = ARABIC_DIACRITICS.sub("", str(text or "").lower())
    text = text.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    text = text.replace("ى", "ي").replace("ة", "ه")
    return NON_WORD.sub(" ", text).strip()


PREFIXES = ("وال", "بال", "كال", "فال", "ال", "لل", "و", "ب", "ل", "ك", "ف", "ت", "ي", "ن", "ا")
SUFFIXES = ("ها", "هم", "هن", "كم", "نا", "ات", "ون", "ين", "ية", "ه", "ي")


def stem(token):
    """جذر تقريبي للكلمة العربية: نشيل السوابق واللواحق المعتادة."""
    word = token
    for prefix in PREFIXES:
        if len(word) - len(prefix) >= 2 and word.startswith(prefix):
            word = word[len(prefix):]
            break
    for suffix in SUFFIXES:
        if len(word) - len(suffix) >= 3 and word.endswith(suffix):
            word = word[: -len(suffix)]
            break
    return word


def tokens(text):
    return {token for token in normalize(text).split() if len(token) > 1}


def similar(left, right):
    """تشابه بين كلمتين: جذر متساوي أو بادئة مشتركة أو نسبة تشابه معقولة."""
    if left == right:
        return True
    left_stem, right_stem = stem(left), stem(right)
    if left_stem == right_stem:
        return True
    if len(left_stem) >= 3 and len(right_stem) >= 3:
        if left_stem.startswith(right_stem) or right_stem.startswith(left_stem):
            return True
    if len(left) >= 4 and len(right) >= 4:
        from difflib import SequenceMatcher

        if SequenceMatcher(None, left_stem, right_stem).ratio() >= 0.72:
            return True
    return False


class Memory:
    def __init__(self, path=None):
        self.path = path

    # ── الكتابة ─────────────────────────────────────────────────────────────
    def remember(self, subject, body, kind="fact", source="chat"):
        subject = str(subject or "").strip()
        body = str(body or "").strip()
        if not body:
            raise ValueError("مفيش حاجة أفتكرها.")
        with store.connect() as connection:
            cursor = connection.execute(
                "INSERT INTO facts (kind, subject, body, source, created_at) VALUES (?, ?, ?, ?, ?)",
                (kind, subject or body[:60], body, source, store.now()),
            )
            return cursor.lastrowid

    def forget(self, fact_id):
        with store.connect() as connection:
            connection.execute("DELETE FROM facts WHERE id = ?", (fact_id,))

    # ── القراءة ─────────────────────────────────────────────────────────────
    def all(self, limit=200):
        with store.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM facts ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in rows]

    def recall(self, query, limit=5, min_score=1):
        """أهم الحقائق اللي ليها علاقة بالطلب الحالي."""
        wanted = tokens(query)
        if not wanted:
            return []
        scored = []
        now = time.time()
        for fact in self.all(500):
            haystack = tokens(f"{fact['subject']} {fact['body']} {fact['kind']}")
            overlap = 0
            for word in wanted:
                if any(similar(word, other) for other in haystack):
                    overlap += 1
            if not overlap:
                continue
            # الأحدث والأنسب يطلع الأول
            age_days = max(0.0, (now - fact["created_at"]) / 86400)
            score = overlap * 2 + 1.0 / (1 + age_days)
            if fact["kind"] in ("preference", "project"):
                score += 0.5
            scored.append((score, fact))
        scored.sort(key=lambda item: item[0], reverse=True)
        chosen = [fact for score, fact in scored if score >= min_score][:limit]
        if chosen:
            self.mark_used([fact["id"] for fact in chosen])
        return chosen

    def mark_used(self, ids):
        if not ids:
            return
        with store.connect() as connection:
            connection.executemany("UPDATE facts SET used_at = ? WHERE id = ?",
                                   [(store.now(), fact_id) for fact_id in ids])

    def context_block(self, query, limit=5):
        """نص جاهز يتحط في الـ prompt."""
        facts = self.recall(query, limit=limit)
        if not facts:
            return ""
        lines = [f"- [{fact['kind']}] {fact['subject']}: {fact['body']}" for fact in facts]
        return "معلومات أعرفها عن المستخدم ومشاريعه:\n" + "\n".join(lines)

    def extract_and_store(self, user_text, provider=None, model=None):
        """يسحب من رسالة المستخدم حقائق تخصه ويحفظها (بدون ما يوقف المحادثة لو فشل)."""
        text = str(user_text or "").strip()
        if len(text) < 8:
            return []
        markers = ["انا ", "أنا ", "اسمي", "بحب", "مش بحب", "بشتغل", "مشروعي", "عايز", "محتاج",
                   "i am ", "my name", "i like", "i work", "my project"]
        lowered = text.lower()
        if not any(marker in lowered or marker in text for marker in markers):
            return []
        saved = []
        saved.append(self.remember(text[:80], text, kind="fact", source="chat"))
        return saved
