import faiss

import numpy as np


class VectorStore:

    def __init__(self):

        self.index = None

        self.texts = []

    def build(

        self,

        embeddings,

        texts
    ):

        dim = len(embeddings[0])

        self.index = faiss.IndexFlatL2(
            dim
        )

        vectors = np.array(

            embeddings

        ).astype("float32")

        self.index.add(vectors)

        self.texts = texts

    def search(

        self,

        embedding,

        k=5
    ):

        vector = np.array(

            [embedding]

        ).astype("float32")

        distances, indices = self.index.search(

            vector,

            k
        )

        results = []

        for idx in indices[0]:

            if idx < len(self.texts):

                results.append(

                    self.texts[idx]
                )

        return results