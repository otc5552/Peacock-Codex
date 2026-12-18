
class VectorMemory:

    def __init__(self):

        self.vectors = []

    def add(
        self,
        text
    ):

        self.vectors.append(text)

    def search(
        self,
        query
    ):

        results = []

        for item in self.vectors:

            if query.lower() in item.lower():

                results.append(item)

        return results
