
class ToolPlanner:

    def select_tools(
        self,
        user_input
    ):

        text = user_input.lower()

        tools = []

        if "pdf" in text:

            tools.append("pdf_tool")

        if "word" in text:

            tools.append("word_tool")

        if "powerpoint" in text:

            tools.append("ppt_tool")

        if "android" in text:

            tools.append("android_builder")

        if "website" in text:

            tools.append("web_builder")

        if not tools:

            tools.append("python_builder")

        return tools
