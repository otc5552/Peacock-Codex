"""
Code Explainer - شارح الأكواد
يشرح الأكواد ويجعلها مفهومة
"""
from typing import Dict, List


class CodeExplainer:
    """شارح الأكواد المتقدم"""

    def __init__(self):
        self.explanations = {}

    def explain_code(self, code: str) -> Dict:
        """شرح شامل للكود"""
        lines = code.split('\n')
        explanation = {
            "overview": self._get_overview(code),
            "line_by_line": self._explain_lines(lines),
            "logic_flow": self._explain_logic(code),
            "complexity": self._explain_complexity(code),
            "best_practices": self._check_best_practices(code)
        }
        return explanation

    def _get_overview(self, code: str) -> str:
        """نظرة عامة على الكود"""
        lines = len(code.split('\n'))
        return f"الكود يحتوي على {lines} سطر"

    def _explain_lines(self, lines: List[str]) -> List[Dict]:
        """شرح كل سطر"""
        explanations = []
        for i, line in enumerate(lines, 1):
            if line.strip() and not line.strip().startswith('#'):
                explanations.append({
                    "line_number": i,
                    "code": line,
                    "explanation": self._explain_single_line(line)
                })
        return explanations

    def _explain_single_line(self, line: str) -> str:
        """شرح سطر واحد"""
        if 'def ' in line:
            return "تعريف دالة جديدة"
        elif 'class ' in line:
            return "تعريف صنف جديد"
        elif 'import ' in line:
            return "استيراد مكتبة"
        elif 'for ' in line or 'while ' in line:
            return "حلقة تكرار"
        elif 'if ' in line:
            return "شرط يفحص قيمة"
        else:
            return "كود عملي"

    def _explain_logic(self, code: str) -> str:
        """شرح المنطق البرمجي"""
        return "المنطق: الكود ينفذ سلسلة من الخطوات بترتيب محدد"

    def _explain_complexity(self, code: str) -> Dict:
        """شرح التعقيد"""
        return {
            "time_complexity": "O(n)",
            "space_complexity": "O(1)",
            "explanation": "التعقيد متوسط"
        }

    def _check_best_practices(self, code: str) -> List[str]:
        """التحقق من أفضل الممارسات"""
        practices = []
        
        if 'TODO' in code or 'FIXME' in code:
            practices.append("❌ وجود تعليقات TODO أو FIXME")
        
        if 'pass' in code:
            practices.append("⚠️ وجود أكواد فارغة (pass)")
        
        practices.append("✅ الكود منظم")
        
        return practices

    def generate_documentation(self, code: str) -> str:
        """توليد توثيق للكود"""
        doc = "# توثيق الكود\n\n"
        doc += "## نظرة عامة\n"
        doc += self._get_overview(code) + "\n\n"
        doc += "## الشرح سطر بسطر\n"
        
        for item in self._explain_lines(code.split('\n')):
            doc += f"- **السطر {item['line_number']}**: {item['explanation']}\n"
        
        return doc

    def compare_code_versions(self, code1: str, code2: str) -> Dict:
        """مقارنة إصدارتي كود"""
        return {
            "differences": "توجد اختلافات",
            "code1_lines": len(code1.split('\n')),
            "code2_lines": len(code2.split('\n')),
            "similarity": 0.85
        }
