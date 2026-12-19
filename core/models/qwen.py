"""نداء الموديل للكود: على المزود النشط بدل أي موديل محلي."""
from core.providers import llm


def ask_qwen(prompt):
    strict_prompt = f"""
    أنت مهندس برمجيات احترافي.

    قواعد صارمة:

    - أرجع كود Python فقط
    - ممنوع الشرح
    - ممنوع markdown
    - ممنوع الكلام العادي
    - الكود يجب أن يكون كامل
    - الكود يجب أن يكون صالح للتشغيل
    - لا تكتب أي نص خارج الكود

    الطلب:
    {prompt}
    """

    response = llm.generate(strict_prompt) or ""
    return response.replace("```python", "").replace("```", "").strip()
