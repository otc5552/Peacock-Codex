import difflib


class CodePatchGenerator:

    def generate(

        self,

        old,

        new
    ):

        diff = difflib.unified_diff(

            old.splitlines(),

            new.splitlines(),

            lineterm=""
        )

        return "\n".join(diff)