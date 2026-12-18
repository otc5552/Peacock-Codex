
class FileEditor:

    def replace_text(
        self,
        path,
        old,
        new
    ):

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as f:

            content = f.read()

        content = content.replace(
            old,
            new
        )

        with open(
            path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(content)

        return True
