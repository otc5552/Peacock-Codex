from core.models.ollama_client import OllamaClient


client = OllamaClient()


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

    response = client.generate(
        "qwen2.5-coder:14b",
        strict_prompt
    )

    response = response.replace(
        "```python",
        ""
    )

    response = response.replace(
        "```",
        ""
    )

    return response.strip()