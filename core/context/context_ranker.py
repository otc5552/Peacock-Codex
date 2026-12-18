
class ContextRanker:

    def rank(
        self,
        user_input,
        files
    ):

        ranked = []

        for file in files:

            score = 0

            if "main" in file:

                score += 5

            if ".py" in file:

                score += 3

            ranked.append(
                (file, score)
            )

        ranked.sort(

            key=lambda x: x[1],

            reverse=True
        )

        return ranked
