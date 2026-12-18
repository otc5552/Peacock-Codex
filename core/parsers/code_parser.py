import re


class CodeParser:

    def extract_code(
        self,
        text
    ):

        # =====================
        # استخراج markdown code
        # =====================

        matches = re.findall(

            r"```(?:python)?(.*?)```",

            text,

            re.DOTALL
        )

        if matches:

            code = matches[0]

        else:

            code = text

        # =====================
        # تنظيف
        # =====================

        code = code.replace(
            "\\n",
            "\n"
        )

        code = code.replace(
            "\\t",
            "\t"
        )

        code = code.strip()

        return code