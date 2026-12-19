"""
🦚 Peacock Codex V2 - نظام الذكاء الاصطناعي المتكامل
القلب الذكي للمشروع - Orchestrator System
"""

__version__ = "2.0.1"


def _enable_utf8_output():
    """المخرجات على ويندوز لما تروح ملف أو pipe بتاخد ترميز النظام (cp1252 مثلًا)،
    وأي طباعة فيها رموز تعبيرية أو عربي بتوقع بـ UnicodeEncodeError.
    بنثبّت UTF-8 مرة واحدة عند استيراد core، فالتطبيق والاختبارات والـ CLI ما يقعوش.
    """
    import sys

    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


_enable_utf8_output()


__app_name__ = "Peacock Codex V2"
__author__ = "Peacock Codex Team"
__all__ = [
    'Orchestrator',
    'Planner', 
    'Executor',
    'Reflector',
    'Memory',
    'Router'
]

from core.orchestrator.orchestrator import Orchestrator
from core.orchestrator.planner import Planner
from core.orchestrator.executor import Executor
from core.orchestrator.reflector import Reflector
from core.memory.memory import Memory
from core.models.router import Router
