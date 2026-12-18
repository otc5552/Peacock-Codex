"""
Suggestion Engine - محرك الاقتراحات الذكية
يقترح تحسينات وحلول تلقائية
"""
from typing import List, Dict, Any


class SuggestionEngine:
    """محرك الاقتراحات المتقدم"""

    def __init__(self):
        self.suggestions = []
        self.suggestion_history = []

    def suggest_code_improvements(self, code: str) -> List[Dict]:
        """اقتراح تحسينات الكود"""
        suggestions = []

        # اقتراح استخدام comprehensions
        if 'for ' in code and 'append(' in code:
            suggestions.append({
                "type": "optimization",
                "title": "استخدم List Comprehension",
                "description": "يمكنك استخدام list comprehension بدلاً من حلقة مع append",
                "priority": "عالي",
                "example": "[x*2 for x in range(10)]"
            })

        # اقتراح استخدام with للملفات
        if 'open(' in code and 'close()' not in code:
            suggestions.append({
                "type": "best_practice",
                "title": "استخدم with للملفات",
                "description": "استخدم with بدلاً من فتح وإغلاق يدوي",
                "priority": "عالي",
                "example": "with open('file.txt') as f:\n    content = f.read()"
            })

        # اقتراح إضافة type hints
        if 'def ' in code and '->' not in code:
            suggestions.append({
                "type": "code_quality",
                "title": "أضف Type Hints",
                "description": "أضف أنواع البيانات للدوال لوضوح أفضل",
                "priority": "متوسط",
                "example": "def greet(name: str) -> str:"
            })

        # اقتراح إضافة docstrings
        if 'def ' in code and '"""' not in code:
            suggestions.append({
                "type": "documentation",
                "title": "أضف Docstrings",
                "description": "وثق الدوال بـ docstrings",
                "priority": "متوسط",
                "example": '"""هذه دالة توضيحية"""'
            })

        self.suggestions = suggestions
        return suggestions

    def suggest_refactoring(self, code: str) -> List[Dict]:
        """اقتراحات إعادة الهيكلة"""
        suggestions = []

        # اقتراح تقسيم الدوال الطويلة
        if len(code.split('\n')) > 50:
            suggestions.append({
                "type": "refactoring",
                "title": "قسّم الدالة الطويلة",
                "description": "الدالة طويلة جداً، قسّمها إلى دوال أصغر",
                "priority": "عالي"
            })

        # اقتراح استخراج دالة
        if code.count('if ') > 3:
            suggestions.append({
                "type": "refactoring",
                "title": "استخرج شروط معقدة",
                "description": "ضع الشروط المعقدة في دوال منفصلة",
                "priority": "متوسط"
            })

        return suggestions

    def suggest_alternatives(self, code_snippet: str) -> List[str]:
        """اقتراح بدائل للكود"""
        alternatives = []

        if 'if-elif-else' in code_snippet or 'if ' in code_snippet:
            alternatives.append("جرب استخدام dictionary للخيارات")
            alternatives.append("جرب استخدام match/case (Python 3.10+)")

        if 'while True' in code_snippet:
            alternatives.append("جرب for loop بدلاً من while True")

        return alternatives

    def suggest_libraries(self, task: str) -> List[Dict]:
        """اقتراح مكتبات مناسبة"""
        suggestions = {
            "web": [
                {"name": "Flask", "description": "إطار ويب خفيف"},
                {"name": "FastAPI", "description": "إطار ويب حديث وسريع"},
                {"name": "Django", "description": "إطار ويب كامل"}
            ],
            "data": [
                {"name": "pandas", "description": "معالجة البيانات"},
                {"name": "numpy", "description": "حسابات علمية"},
                {"name": "polars", "description": "معالجة بيانات سريعة"}
            ],
            "testing": [
                {"name": "pytest", "description": "اختبار شامل"},
                {"name": "unittest", "description": "اختبار مدمج"},
                {"name": "doctest", "description": "اختبار من التوثيق"}
            ]
        }
        return suggestions.get(task.lower(), [])

    def get_next_steps(self, current_code: str) -> List[str]:
        """الخطوات التالية المقترحة"""
        steps = [
            "1. اختبر الكود",
            "2. أضف معالجة الأخطاء",
            "3. وثق الدالات",
            "4. أضف Unit Tests",
            "5. راجع الأداء"
        ]
        return steps

    def get_learning_suggestions(self, topic: str) -> List[str]:
        """اقتراحات تعليمية"""
        suggestions = {
            "async": [
                "تعلم async/await",
                "فهم event loops",
                "practicum Coroutines"
            ],
            "oop": [
                "تعلم الوراثة",
                "فهم Polymorphism",
                "practicum Design Patterns"
            ]
        }
        return suggestions.get(topic, [])
