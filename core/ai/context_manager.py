"""
Context Manager - مدير السياق
يتتبع السياق والمتغيرات والتاريخ
"""
from typing import Dict, Any, List
import json


class ContextManager:
    """مدير السياق الذكي"""

    def __init__(self):
        self.current_context = {}
        self.context_history = []
        self.variables = {}
        self.files_open = {}
        self.conversation_history = []

    def set_context(self, key: str, value: Any) -> None:
        """تعيين السياق"""
        self.current_context[key] = value
        self._save_to_history()

    def get_context(self, key: str, default: Any = None) -> Any:
        """الحصول على السياق"""
        return self.current_context.get(key, default)

    def add_variable(self, name: str, value: Any, dtype: str = None) -> None:
        """إضافة متغير"""
        self.variables[name] = {
            "value": value,
            "type": dtype or type(value).__name__,
            "timestamp": str(__import__('datetime').datetime.now())
        }

    def get_variable(self, name: str) -> Any:
        """الحصول على متغير"""
        if name in self.variables:
            return self.variables[name]["value"]
        return None

    def list_variables(self) -> Dict:
        """قائمة المتغيرات"""
        return self.variables

    def set_file_context(self, file_path: str, content: str) -> None:
        """تعيين السياق للملف"""
        self.files_open[file_path] = {
            "content": content,
            "lines": len(content.split('\n')),
            "size": len(content)
        }

    def get_file_context(self, file_path: str) -> Dict:
        """الحصول على سياق الملف"""
        return self.files_open.get(file_path, {})

    def add_conversation_turn(self, user_message: str, assistant_response: str) -> None:
        """إضافة دور في المحادثة"""
        self.conversation_history.append({
            "user": user_message,
            "assistant": assistant_response,
            "timestamp": str(__import__('datetime').datetime.now())
        })

    def get_conversation_history(self, limit: int = 10) -> List[Dict]:
        """الحصول على تاريخ المحادثة"""
        return self.conversation_history[-limit:]

    def get_recent_context(self) -> Dict:
        """الحصول على السياق الحالي الكامل"""
        return {
            "current": self.current_context,
            "variables": len(self.variables),
            "files": list(self.files_open.keys()),
            "conversation_turns": len(self.conversation_history)
        }

    def _save_to_history(self) -> None:
        """حفظ السياق في التاريخ"""
        self.context_history.append(dict(self.current_context))

    def get_context_history(self) -> List[Dict]:
        """الحصول على تاريخ السياق"""
        return self.context_history[-5:]  # آخر 5 سياقات

    def clear_context(self) -> None:
        """مسح السياق"""
        self.current_context.clear()
        self.variables.clear()
        self.files_open.clear()

    def export_context(self) -> str:
        """تصدير السياق كـ JSON"""
        return json.dumps({
            "context": self.current_context,
            "variables": self.variables,
            "files": list(self.files_open.keys())
        }, ensure_ascii=False, indent=2)
