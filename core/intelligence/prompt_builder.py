class PromptBuilder:

    def build_coding_prompt(
        self,
        translated_input,
        attention_data
    ):

        return f"""
        أنت وكيل برمجة احترافي.

        المطلوب:
        {translated_input}

        قواعد مهمة:
        - اكتب كود كامل
        - لا تشرح كثيرًا
        - ركز على التنفيذ

        بيانات الانتباه:
        {attention_data}
        """