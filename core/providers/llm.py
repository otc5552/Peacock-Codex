"""نداء الموديل من الطبقات القديمة (qwen/router/ai_engine).

كل النداءات بتمشي على المزود النشط في إعدادات التطبيق: NVIDIA NIM أو OpenRouter
أو OpenCode، بنفس المفاتيح اللي متظبطة في التطبيق.
"""


def manager():
    from core.providers.provider_manager import ProviderManager

    return ProviderManager()


def generate(prompt, model=None, timeout=180):
    """يرجع نص الرد، وبيرفع استثناء لو المزود مش متظبط أو فشل."""
    return manager().generate(prompt, model, timeout=timeout)


def models():
    return manager().models()
