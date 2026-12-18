class TokenBudgetManager:

    def limit(

        self,

        chunks,

        budget=4000
    ):

        result = []

        total = 0

        for chunk in chunks:

            size = len(chunk)

            if total + size > budget:

                break

            result.append(chunk)

            total += size

        return result