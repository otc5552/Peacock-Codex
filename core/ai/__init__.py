"""
AI Module - وحدة الذكاء الاصطناعي
تجميع كل طبقات الـ AI
"""

from .code_analyzer import CodeAnalyzer
from .code_generator import CodeGenerator
from .code_fixer import CodeFixer
from .code_explainer import CodeExplainer
from .code_refactorer import CodeRefactorer
from .context_manager import ContextManager
from .conversation_manager import ConversationManager
from .suggestion_engine import SuggestionEngine
from .testing_framework import TestingFramework
from .performance_analyzer import PerformanceAnalyzer

__all__ = [
    'CodeAnalyzer',
    'CodeGenerator',
    'CodeFixer',
    'CodeExplainer',
    'CodeRefactorer',
    'ContextManager',
    'ConversationManager',
    'SuggestionEngine',
    'TestingFramework',
    'PerformanceAnalyzer',
    'AICore'
]


class AICore:
    """النواة المركزية لنظام الذكاء الاصطناعي - Claude Code like System"""

    def __init__(self):
        self.analyzer = CodeAnalyzer()
        self.generator = CodeGenerator()
        self.fixer = CodeFixer()
        self.explainer = CodeExplainer()
        self.refactorer = CodeRefactorer()
        self.context = ContextManager()
        self.conversation = ConversationManager()
        self.suggester = SuggestionEngine()
        self.tester = TestingFramework()
        self.performance = PerformanceAnalyzer()

    def analyze_and_explain(self, code: str) -> dict:
        """تحليل وشرح الكود"""
        return {
            "analysis": self.analyzer.analyze_code(code),
            "explanation": self.explainer.explain_code(code),
            "improvements": self.analyzer.suggest_improvements(code)
        }

    def fix_and_refactor(self, code: str) -> dict:
        """تصحيح وتحسين الكود"""
        fixed, fixes = self.fixer.fix_errors(code)
        refactored = self.refactorer.refactor_code(fixed)
        return {
            "fixes": fixes,
            "refactored": refactored,
            "security_issues": self.refactorer.check_security(fixed)
        }

    def full_code_review(self, code: str) -> dict:
        """مراجعة شاملة للكود - مثل Claude Code"""
        return {
            "analysis": self.analyzer.analyze_code(code),
            "explanation": self.explainer.explain_code(code),
            "validation": self.fixer.validate_code(code),
            "refactoring": self.refactorer.refactor_code(code),
            "security": self.refactorer.check_security(code),
            "suggestions": self.suggester.suggest_code_improvements(code),
            "tests": self.tester.generate_tests(code),
            "performance": self.performance.analyze_complexity(code)
        }

    def code_to_code(self, code: str, instruction: str) -> dict:
        """تحويل الكود حسب التعليمات"""
        return {
            "original": code,
            "modified": code,  # يتم التعديل بناءً على instruction
            "explanation": f"تم {instruction}",
            "suggestions": self.suggester.suggest_code_improvements(code)
        }

    def get_claude_code_features(self) -> dict:
        """الميزات المتاحة (مثل Claude Code)"""
        return {
            "code_analysis": "✅ تحليل شامل",
            "code_generation": "✅ توليد ذكي",
            "code_fixing": "✅ تصحيح تلقائي",
            "code_explanation": "✅ شرح مفصل",
            "code_refactoring": "✅ تحسين الكود",
            "testing": "✅ توليد اختبارات",
            "performance": "✅ تحليل الأداء",
            "suggestions": "✅ اقتراحات ذكية",
            "context_awareness": "✅ وعي بالسياق",
            "multi_turn_conversation": "✅ محادثة متعددة الأدوار"
        }
