"""
Code Analyzer - محلل الأكواد
يحلل الأكواد الموجودة ويفهم هيكلها وتعقيدها
"""
import ast
import re
from typing import Dict, List, Any


class CodeAnalyzer:
    """محلل الأكواد المتقدم"""

    def __init__(self):
        self.analysis_cache = {}

    def analyze_code(self, code: str) -> Dict[str, Any]:
        """تحليل شامل للكود"""
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return {
                "status": "خطأ",
                "error": str(e),
                "has_syntax_error": True
            }

        analysis = {
            "status": "نجح",
            "has_syntax_error": False,
            "functions": self._extract_functions(tree),
            "classes": self._extract_classes(tree),
            "imports": self._extract_imports(tree),
            "complexity": self._calculate_complexity(code),
            "quality_score": 0,
            "issues": [],
            "dependencies": self._extract_dependencies(code),
            "code_length": len(code),
            "lines": len(code.split('\n'))
        }

        analysis["quality_score"] = self._calculate_quality_score(analysis)
        return analysis

    def _extract_functions(self, tree) -> List[Dict]:
        """استخراج معلومات الدوال"""
        functions = []
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                functions.append({
                    "name": node.name,
                    "params": len(node.args.args),
                    "decorators": len(node.decorator_list),
                    "is_async": isinstance(node, ast.AsyncFunctionDef)
                })
        return functions

    def _extract_classes(self, tree) -> List[Dict]:
        """استخراج معلومات الأصناف"""
        classes = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                classes.append({
                    "name": node.name,
                    "methods": len([n for n in node.body if isinstance(n, ast.FunctionDef)]),
                    "bases": len(node.bases)
                })
        return classes

    def _extract_imports(self, tree) -> List[str]:
        """استخراج الواردات"""
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                imports.append(node.module or "")
        return list(set(imports))

    def _extract_dependencies(self, code: str) -> List[str]:
        """استخراج المكتبات المستخدمة"""
        pattern = r'(?:^|\n)\s*(?:from|import)\s+(\w+)'
        matches = re.findall(pattern, code, re.MULTILINE)
        return list(set(matches))

    def _calculate_complexity(self, code: str) -> Dict:
        """حساب تعقيد الكود"""
        lines = code.split('\n')
        complexity = {
            "cyclomatic": 1,
            "nesting_level": 0,
            "function_count": len(re.findall(r'def\s+\w+\s*\(', code))
        }

        max_indent = 0
        for line in lines:
            if line.strip():
                indent = len(line) - len(line.lstrip())
                max_indent = max(max_indent, indent // 4)

        complexity["nesting_level"] = max_indent
        return complexity

    def _calculate_quality_score(self, analysis: Dict) -> float:
        """حساب درجة جودة الكود"""
        score = 100
        
        # تقليل النقاط بناءً على المشاكل
        if analysis["complexity"]["nesting_level"] > 5:
            score -= 10
        if len(analysis["functions"]) > 20:
            score -= 5
        if len(analysis["lines"]) > 500:
            score -= 5

        return max(0, min(100, score))

    def suggest_improvements(self, code: str) -> List[str]:
        """اقتراح تحسينات"""
        suggestions = []
        analysis = self.analyze_code(code)

        if analysis["complexity"]["nesting_level"] > 4:
            suggestions.append("⚠️ تقليل مستويات التعشيش (Nesting)")

        if len(analysis["functions"]) > 15:
            suggestions.append("⚠️ تقسيم الملف إلى ملفات متعددة")

        if len(analysis["lines"]) > 300:
            suggestions.append("⚠️ الملف كبير جداً، قسمه إلى وحدات صغيرة")

        return suggestions
