"""
🧠 Router - العقل المدبر
بيوجّه الطلب للمزود النشط (NVIDIA NIM أو OpenRouter أو OpenCode).
"""
from typing import List, Optional

from core.providers import llm


class Router:
    def __init__(self):
        self.available_models = self._detect_models()
        self.coder_model = self.available_models[0] if self.available_models else None
        self.chat_model = self.coder_model

    def _detect_models(self) -> List[str]:
        try:
            return list(llm.models() or [])
        except Exception:
            return []

    def list_available_models(self) -> List[str]:
        return self.available_models

    def _is_code_task(self, prompt: str) -> bool:
        code_keywords = [
            "اكتب كود", "برمج", "كود", "صنع", "html", "css", "javascript",
            "python", "موقع", "تطبيق", "لعبة", "game", "app", "website",
            "دالة", "كلاس", "اعمل", "يبني", "صمم", "أنشئ", "fix", "debug",
            "صلح", "حل", "error", "خطأ", "برنامج", "function", "class"
        ]
        prompt_lower = prompt.lower()
        return any(keyword in prompt_lower for keyword in code_keywords)

    def send_message(self, prompt: str, model_name: Optional[str] = None, timeout: int = 180) -> str:
        try:
            return llm.generate(prompt, model_name, timeout=timeout)
        except Exception as exc:
            return f"خطأ: {exc}"
