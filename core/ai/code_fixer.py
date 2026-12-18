"""
Code Fixer - مصحح الأكواد
يكتشف ويصحح الأخطاء في الأكواد
"""
import re
from typing import Dict, List, Tuple


class CodeFixer:
    """مصحح الأكواد الذكي"""

    def __init__(self):
        self.error_patterns = self._init_error_patterns()
        self.fixes_applied = []

    def _init_error_patterns(self) -> Dict:
        """تهيئة أنماط الأخطاء الشائعة"""
        return {
            "missing_colon": (r'(if|else|elif|for|while|def|class)\s+.*[^\s:]$', 'missing colon'),
            "incorrect_indent": (r'^(\S)', 'indentation error'),
            "missing_parenthesis": (r'.*\($', 'missing closing parenthesis'),
            "unused_import": (r'^import\s+(\w+)', 'potentially unused import')
        }

    def find_errors(self, code: str) -> List[Dict]:
        """العثور على الأخطاء"""
        errors = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # التحقق من الأخطاء الشائعة
            if line.strip() and not line.strip().startswith('#'):
                if re.search(r'(if|for|while|def|class)\s+.*[^\s:]$', line):
                    errors.append({
                        "line": i,
                        "type": "missing_colon",
                        "message": "ربما ينقص الكود ':'",
                        "code": line
                    })
        
        return errors

    def fix_errors(self, code: str) -> Tuple[str, List[Dict]]:
        """إصلاح الأخطاء"""
        errors = self.find_errors(code)
        fixed_code = code
        fixes = []

        for error in errors:
            if error["type"] == "missing_colon":
                old_line = error["code"]
                new_line = old_line + ":"
                fixed_code = fixed_code.replace(old_line, new_line)
                fixes.append({
                    "line": error["line"],
                    "fix": "إضافة ':'",
                    "before": old_line,
                    "after": new_line
                })

        self.fixes_applied.extend(fixes)
        return fixed_code, fixes

    def suggest_fixes(self, code: str, error_message: str) -> List[str]:
        """اقتراح إصلاحات للأخطاء"""
        suggestions = []

        if "SyntaxError" in error_message:
            suggestions.append("❌ خطأ في الصيغة - تحقق من الأقواس والنقاط")
        elif "IndentationError" in error_message:
            suggestions.append("⚠️ خطأ في المحاذاة - تأكد من مستويات الإزاحة")
        elif "NameError" in error_message:
            suggestions.append("❌ متغير غير معرّف - تحقق من أسماء المتغيرات")
        elif "TypeError" in error_message:
            suggestions.append("❌ خطأ في النوع - تحقق من أنواع البيانات")

        return suggestions

    def refactor_code(self, code: str) -> str:
        """تحسين وإعادة هيكلة الكود"""
        # إزالة المسافات الزائدة
        code = re.sub(r'\s+', ' ', code)
        # إضافة مسافات حول العمليات
        code = re.sub(r'([=+\-*/])', r' \1 ', code)
        return code

    def validate_code(self, code: str) -> Dict:
        """التحقق من صحة الكود"""
        try:
            compile(code, '<string>', 'exec')
            return {"is_valid": True, "errors": []}
        except SyntaxError as e:
            return {
                "is_valid": False,
                "errors": [str(e)],
                "line": e.lineno
            }
