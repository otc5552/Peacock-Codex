"""
قرار التوجيه: يفهم نية الطلب ويقرر إزاي يتنفّذ قبل ما ننده الموديل.

المصدر: وحدة `decision_engine` و`intent_detector` وذاكرتي المحادثة من ريبو
AI-Agent-System بتاع المستخدم، اتنقلوا هنا كباكدج واحد واتوصلوا بحلقة الوكيل.
"""
from .intent_detector import Intent, IntentDetector
from .decision_engine import Decision, DecisionEngine
from .short_term import ShortTermMemory, Turn
from .long_term import LongTermMemory

_DETECTOR = IntentDetector()
_ENGINE = DecisionEngine()


def route(text, context=None):
    """يرجع (النية، القرار) لنص المستخدم. detect بيرجع (النية، الثقة، الأنماط)."""
    intent, confidence, patterns = _DETECTOR.detect(text or "")
    decision = _ENGINE.decide(intent, text or "", context or [])
    decision.confidence = round((decision.confidence + confidence) / 2, 2)
    decision.matched = list(patterns)
    return intent, decision


__all__ = [
    "Intent",
    "IntentDetector",
    "Decision",
    "DecisionEngine",
    "ShortTermMemory",
    "Turn",
    "LongTermMemory",
    "route",
]
