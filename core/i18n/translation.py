"""
ترجمة نص عن طريق مزود المحادثة المستخدم في التطبيق.

المصدر: `translation_layer.py` من ريبو peacockAI_Studio، بس بدل ما كان بيعتمد
على عميل OpenRouter ثابت، بقى بياخد أي مزود متوصل في التطبيق.
"""
LANGUAGES = {
    "ar": "العربية",
    "en": "English",
    "fr": "Français",
    "de": "Deutsch",
    "es": "Español",
    "tr": "Türkçe",
}

PROMPT = """ترجم النص ده لـ {target}. لو النص أصلاً بالهدف رجّعه زي ما هو.

قواعد:
- ترجمة طبيعية زي اللي بيتكلم اللغة، مش ترجمة حرفية.
- حافظ على تنسيق النص (أسطر، نقاط، أكواد، أسماء علم).
- رد بالترجمة بس، من غير أي شرح أو تعليق.

النص:
{text}
"""


def translate(text, target="ar", provider=None, model=None, timeout=120):
    """يرجع النص مترجم، أو بيرفع ValueError لو المدخلات ناقصة."""
    text = str(text or "").strip()
    if not text:
        raise ValueError("مفيش نص أترجمه.")
    if provider is None:
        raise ValueError("مفيش مزود متاح للترجمة.")
    target_key = str(target or "ar").lower()
    target_name = LANGUAGES.get(target_key, target_key)
    prompt = PROMPT.format(target=target_name, text=text[:6000])
    out = (provider.generate(prompt, model, timeout=timeout) or "").strip()
    if not out:
        raise ValueError("المزود مارجعش ترجمة.")
    return out
