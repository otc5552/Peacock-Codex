class SmartEditor:

    def replace_line(

        self,

        content,

        old,

        new
    ):

        return content.replace(
            old,
            new
        )

    def append_code(

        self,

        content,

        code
    ):

        return content + "\n" + code