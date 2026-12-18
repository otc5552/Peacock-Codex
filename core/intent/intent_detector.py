from dataclasses import dataclass


@dataclass
class IntentResult:
    action: str
    confidence: float
    reason: str


class IntentClassifier:
    """Lightweight command intent detection before model routing."""

    IMAGE_WORDS = (
        "صورة", "صور", "ارسم", "رسم", "تخيل", "لوحة", "بوستر", "لوجو",
        "image", "photo", "picture", "draw", "logo", "poster",
    )
    VIDEO_WORDS = (
        "فيديو", "مقطع", "انيميشن", "تحريك", "موشن", "video", "animation",
        "clip", "movie",
    )
    SEARCH_WORDS = (
        "ابحث", "بحث", "دور", "على الانترنت", "في الانترنت", "مواقع",
        "مصادر", "آخر", "احدث", "latest", "search", "web", "internet",
        "research",
    )
    FILE_WORDS = (
        "ملف", "وورد", "word", "باور", "powerpoint", "pdf", "ريدمي",
        "readme", "اضغط", "فك الضغط", "zip", "archive",
    )
    APP_WORDS = (
        "تطبيق", "برنامج", "موقع", "لعبة", "كود", "ابني", "اصنع",
        "app", "website", "game", "code", "build",
    )

    @classmethod
    def detect(cls, text):
        prompt = (text or "").lower()
        checks = (
            ("video", cls.VIDEO_WORDS, "طلب توليد أو تعديل فيديو"),
            ("image", cls.IMAGE_WORDS, "طلب توليد أو تعديل صورة"),
            ("search", cls.SEARCH_WORDS, "طلب بحث على الانترنت"),
            ("file", cls.FILE_WORDS, "طلب إنشاء أو تعديل ملفات"),
            ("app", cls.APP_WORDS, "طلب بناء تطبيق أو كود"),
        )
        for action, words, reason in checks:
            if any(word in prompt for word in words):
                return IntentResult(action=action, confidence=0.86, reason=reason)
        return IntentResult(action="chat", confidence=0.55, reason="محادثة عامة")

    @classmethod
    def as_dict(cls, text):
        result = cls.detect(text)
        return {
            "action": result.action,
            "confidence": result.confidence,
            "reason": result.reason,
        }
