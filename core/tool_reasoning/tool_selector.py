
class ToolSelector:

    def select(
        self,
        user_input
    ):

        text = user_input.lower()

        tools = []

        if "apk" in text:

            tools.append(
                "android_builder"
            )

        if "موقع" in text:

            tools.append(
                "web_builder"
            )

        if "pdf" in text:

            tools.append(
                "pdf_engine"
            )

        if "بايثون" in text:

            tools.append(
                "python"
            )

        return tools
