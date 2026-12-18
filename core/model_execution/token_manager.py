class TokenManager:

    def count(

        self,

        text
    ):

        return len(
            text.split()
        )

    def limit(

        self,

        text,

        max_tokens=4000
    ):

        words = text.split()

        return " ".join(

            words[:max_tokens]
        )