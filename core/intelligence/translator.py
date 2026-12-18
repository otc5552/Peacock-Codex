from core.models.qwen import ask_qwen


class Translator:

    def translate_for_coder(self, user_input):

        prompt = f"""
        أنت مترجم تقني احترافي.

        حول طلب المستخدم إلى وصف برمجي واضح
        لموديل برمجة AI.

        طلب المستخدم:
        {user_input}

        المطلوب:
        - وصف تقني واضح
        - بدون شرح طويل
        - ركز على التنفيذ
        """

        return ask_qwen(prompt)