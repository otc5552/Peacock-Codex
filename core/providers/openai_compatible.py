"""
مزوّد متوافق مع واجهة OpenAI: /chat/completions و /models.

بيشتغل مع NVIDIA NIM و OpenRouter و OpenCode وأي خدمة بتتكلم نفس الشكل.
المفتاح بيتقري من متغير بيئة، ومابيتحفظش في أي ملف جوه المشروع.
"""
import os

from core.providers.base_provider import BaseProvider, ProviderError

DEFAULT_TIMEOUT = 180


class OpenAICompatibleProvider(BaseProvider):
    def __init__(self, provider_id, name, base_url, api_key_env, models=None, default_model=None, models_url=None):
        self.id = provider_id
        self.name = name
        self.base_url = (base_url or "").rstrip("/")
        self.api_key_env = api_key_env
        self.models_url = (models_url or f"{self.base_url}/models").rstrip("/")
        self.models = list(models or [])
        self.default_model = default_model or (self.models[0] if self.models else None)
        self.last_models_error = None

    # ── المفتاح ──────────────────────────────────────────────────────────────
    def api_key(self):
        return (os.environ.get(self.api_key_env) or "").strip()

    def is_configured(self):
        return bool(self.api_key())

    def status(self):
        if not self.is_configured():
            return f"محتاج مفتاح في {self.api_key_env}"
        return f"جاهز ({self.api_key_env})"

    # ── النماذج ──────────────────────────────────────────────────────────────
    def list_models(self, timeout=20):
        """بيجيب قائمة النماذج من المزود، ويرجع القائمة المحفوظة لو فشل."""
        try:
            import requests
        except ImportError:
            return list(self.models)
        try:
            response = requests.get(
                self.models_url, headers=self._headers(), timeout=timeout
            )
            if response.status_code != 200:
                self.last_models_error = f"HTTP {response.status_code}: {self._short(response, 200)}"
                return list(self.models)
            data = response.json().get("data") or []
            ids = [item.get("id") for item in data if item.get("id")]
            if ids:
                self.models = sorted(set(ids))
                self.last_models_error = None
        except Exception as exc:
            self.last_models_error = f"{type(exc).__name__}: {exc}"
        return list(self.models)

    def _headers(self):
        headers = {"Content-Type": "application/json"}
        key = self.api_key()
        if key:
            headers["Authorization"] = f"Bearer {key}"
        if self.id == "openrouter":
            headers["HTTP-Referer"] = "https://github.com/otc5552/peacock_codex"
            headers["X-Title"] = "Peacock Codex V2"
        return headers

    # ── التوليد ──────────────────────────────────────────────────────────────
    def generate(self, prompt, model=None, timeout=DEFAULT_TIMEOUT):
        try:
            import requests
        except ImportError:
            raise ProviderError("مكتبة requests مش متسطبة. شغل: pip install -r requirements.txt")

        if not self.is_configured():
            raise ProviderError(
                f"مفتاح {self.name} مش متظبط. حط المفتاح في متغير البيئة "
                f"{self.api_key_env} وشغل التطبيق تاني."
            )

        model = model or self.default_model
        if not model:
            raise ProviderError(f"مفيش موديل مختار لـ {self.name}.")

        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json=payload,
                timeout=timeout,
            )
        except requests.exceptions.Timeout:
            raise ProviderError(f"{self.name} ماردش في الوقت ({timeout} ثانية).")
        except requests.exceptions.ConnectionError:
            raise ProviderError(f"مفيش اتصال بـ {self.name} ({self.base_url}).")
        except Exception as exc:
            raise ProviderError(f"خطأ غير متوقع من {self.name}: {type(exc).__name__}") from exc

        if response.status_code in (401, 403):
            raise ProviderError(
                f"{self.name} رفض المفتاح (HTTP {response.status_code}). "
                f"راجع {self.api_key_env}."
            )
        if response.status_code == 404:
            raise ProviderError(
                f"{self.name}: الموديل {model} مش موجود على العنوان ده (HTTP 404)."
            )
        if response.status_code == 429:
            raise ProviderError(f"{self.name}: تجاوزت حد الطلبات (HTTP 429). جرب بعد شوية.")
        if response.status_code >= 400:
            raise ProviderError(f"{self.name} رجع خطأ HTTP {response.status_code}.")

        try:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
        except Exception as exc:
            raise ProviderError(f"رد غير متوقع من {self.name}.") from exc
        if not str(content or "").strip():
            raise ProviderError(f"{self.name} رجع رد فاضي.")
        return content


    # ── أدوات (tool calling) ────────────────────────────────────────────────
    def chat_with_tools(self, messages, tools, model=None, timeout=DEFAULT_TIMEOUT):
        """نداء واحد لموديل مع تعريف الأدوات. بيرجع dict فيه ok و message أو error."""
        try:
            import requests
        except ImportError:
            return {"ok": False, "error": "مكتبة requests مش متسطبة"}

        if not self.is_configured():
            return {"ok": False, "error": f"مفتاح {self.name} مش متظبط ({self.api_key_env})"}

        model = model or self.default_model
        if not model:
            return {"ok": False, "error": f"مفيش موديل مختار لـ {self.name}"}

        payload = {
            "model": model,
            "messages": messages,
            "tools": tools,
            "tool_choice": "auto",
            "stream": False,
        }
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json=payload,
                timeout=timeout,
            )
        except requests.exceptions.Timeout:
            return {"ok": False, "error": f"{self.name} ماردش في الوقت ({timeout} ثانية)"}
        except requests.exceptions.ConnectionError:
            return {"ok": False, "error": f"مفيش اتصال بـ {self.name}"}
        except Exception as exc:
            return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

        if response.status_code >= 400:
            return {
                "ok": False,
                "error": f"HTTP {response.status_code}: {self._short(response, 300)}",
            }
        try:
            return {"ok": True, "message": response.json()["choices"][0]["message"]}
        except Exception:
            return {"ok": False, "error": f"رد غير متوقع: {self._short(response, 300)}"}

    @staticmethod
    def _short(response, limit=400):
        try:
            return response.text[:limit]
        except Exception:
            return ""
