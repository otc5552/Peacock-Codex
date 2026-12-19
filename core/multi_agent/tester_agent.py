from core.multi_agent.base_agent import BaseAgent


class TesterAgent(BaseAgent):
    def __init__(self):
        super().__init__("Tester Agent")

    def test(self, code):
        """فحص نحو بس، مش اختبارات: النجاح هنا معناه الكود بيتصرف نحويًا."""
        try:
            compile(str(code or ""), "<multi-agent>", "exec")
        except SyntaxError as exc:
            return {"success": False, "tests": 0, "error": f"SyntaxError: {exc}"}
        return {"success": False, "tests": 0,
                "note": "الكود سليم نحويًا، لكن مفيش اختبارات اتنفذت"}
