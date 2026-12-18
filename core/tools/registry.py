"""Tool Registry - سجل الأدوات والدوال المتاحة"""
import logging
from typing import Dict, Callable, Any

_log = logging.getLogger(__name__)


class ToolRegistry:
    """سجل الأدوات المركزي"""

    def __init__(self):
        self.tools: Dict[str, Dict[str, Any]] = {}

    def register_tool(self, name: str, func: Callable, description: str = "") -> None:
        """تسجيل أداة جديدة"""
        self.tools[name] = {
            "function": func,
            "description": description,
            "registered_at": __import__('datetime').datetime.now().isoformat()
        }
        _log.debug("registered tool: %s", name)

    def execute_tool(self, name: str, *args, **kwargs) -> Any:
        """تنفيذ أداة"""
        if name not in self.tools:
            raise Exception(f"tool not found: {name}")

        try:
            result = self.tools[name]["function"](*args, **kwargs)
            return {"status": "نجح", "result": result}
        except Exception as e:
            return {"status": "فشل", "error": str(e)}

    def list_tools(self) -> Dict[str, str]:
        """قائمة الأدوات المتاحة"""
        return {
            name: data["description"]
            for name, data in self.tools.items()
        }

    def get_tool(self, name: str) -> Dict[str, Any]:
        """الحصول على معلومات أداة"""
        if name not in self.tools:
            raise Exception(f"tool not found: {name}")
        return self.tools[name]


# Instance عام للسجل
registry = ToolRegistry()


# دوال للتوافق مع الكود القديم
def register_tool(name, tool_func, description=""):
    registry.register_tool(name, tool_func, description)


def execute_tool(name, *args, **kwargs):
    return registry.execute_tool(name, *args, **kwargs)


def list_tools():
    return registry.list_tools()