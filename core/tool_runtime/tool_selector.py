class ToolSelector:

    def select(

        self,

        user_input,

        registry
    ):

        text = user_input.lower()

        selected = []

        if "ملف" in text:

            selected.append(
                "file_tool"
            )

        if (

            "شغل" in text

            or

            "نفذ" in text
        ):

            selected.append(
                "terminal_tool"
            )

        return [

            registry.get(t)

            for t in selected

            if registry.get(t)
        ]