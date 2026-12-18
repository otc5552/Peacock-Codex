class RelevanceScorer:

    def score(

        self,

        query,

        chunk
    ):

        query_words = query.lower().split()

        score = 0

        for word in query_words:

            if word in chunk.lower():

                score += 1

        return score