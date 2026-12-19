"""عقد المزودين الموحد.

generate(prompt, model=None, timeout=...) بيرجع نص الرد، وبيفشل
باستثناء ProviderError — مش بيرجع نص خطأ يتعامل معاه المستدعي كأنه
محتوى حقيقي وينفذه.
"""


class ProviderError(RuntimeError):
    """فشل مزود نموذج: مفتاح ناقص، شبكة، HTTP، أو رد فاضي/غير متوقع."""


class BaseProvider:
    def generate(self, prompt, model=None, timeout=None):
        raise NotImplementedError

    def chat_with_tools(self, messages, tools, model=None, timeout=None):
        return {"ok": False, "error": "المزود ده مش بيدعم نداء الأدوات"}
