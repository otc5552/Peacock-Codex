
import difflib


class DiffManager:

    def compare(
        self,
        old_text,
        new_text
    ):

        diff = difflib.unified_diff(

            old_text.splitlines(),

            new_text.splitlines(),

            lineterm=""
        )

        return "\\n".join(diff)
