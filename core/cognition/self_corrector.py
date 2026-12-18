from core.models.deepseek import ask_deepseek


class SelfCorrector:

    def fix_code(
        self,
        code,
        error
    ):

        prompt = f"""
        أصلح الكود التالي.

        الخطأ:
        {error}

        الكود:
        {code}

        المطلوب:
        - إصلاح كامل
        - إعادة الكود كامل
        """

        return ask_deepseek(prompt)