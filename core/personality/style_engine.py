
class StyleEngine:

    def rewrite(
        self,
        text
    ):

        replacements = {

            "مرحبا":
            "يا صديقي 😄",

            "حسنًا":
            "تمام 😄🔥",

            "يمكن":
            "غالبًا 😄"
        }

        for old, new in replacements.items():

            text = text.replace(
                old,
                new
            )

        return text
