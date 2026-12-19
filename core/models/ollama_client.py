class OllamaClient:

    def __init__(self):

        self.base_url = "http://localhost:11434/api/chat"

    def generate(self, model, prompt, timeout=600):
        data = self._chat(
            model,
            [{"role": "user", "content": prompt}],
            timeout=timeout,
        )
        content = ((data.get("message") or {}).get("content") or "").strip()
        if not content:
            raise RuntimeError("Ollama رجع رد فاضي (الموديل موجود؟)")
        return content

    def chat_with_tools(self, model, messages, tools, timeout=180):
        """نداء /api/chat مع أدوات. بيرجع dict ok/message أو ok=False/error."""
        try:
            data = self._chat(model, messages, tools=tools, timeout=timeout)
        except Exception as exc:
            return {"ok": False, "error": str(exc)}
        message = data.get("message") or {}
        if not message.get("content") and not message.get("tool_calls"):
            return {"ok": False, "error": "Ollama رجع رد فاضي (الموديل موجود؟)"}
        return {"ok": True, "message": message}

    def _chat(self, model, messages, tools=None, timeout=600):
        try:
            import requests
        except ImportError as exc:
            raise RuntimeError(
                "requests is not installed. Run: pip install -r requirements.txt"
            ) from exc
        payload = {"model": model, "messages": messages, "stream": False}
        if tools:
            payload["tools"] = tools
        try:
            response = requests.post(self.base_url, json=payload, timeout=timeout)
        except requests.exceptions.Timeout as exc:
            raise RuntimeError("انتهى وقت الانتظار من Ollama") from exc
        except requests.exceptions.ConnectionError as exc:
            raise RuntimeError("فشل الاتصال بـ Ollama") from exc
        if response.status_code >= 400:
            raise RuntimeError(f"Ollama رجع خطأ HTTP {response.status_code}")
        try:
            return response.json()
        except Exception as exc:
            raise RuntimeError("رد Ollama مش JSON صالح") from exc
