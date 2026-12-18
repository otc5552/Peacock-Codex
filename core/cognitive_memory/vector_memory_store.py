import faiss
import numpy as np
import pickle
import os


class VectorMemoryStore:

    def __init__(self):

        self.dimension = 384

        self.index = faiss.IndexFlatL2(
            self.dimension
        )

        self.memories = []

    def add(

        self,

        embedding,

        memory
    ):

        vector = np.array(

            [embedding]

        ).astype("float32")

        self.index.add(vector)

        self.memories.append(
            memory
        )

    def search(

        self,

        embedding,

        k=5
    ):

        if len(self.memories) == 0:

            return []

        vector = np.array(

            [embedding]

        ).astype("float32")

        distances, indices = self.index.search(

            vector,

            min(k, len(self.memories))
        )

        results = []

        for idx in indices[0]:

            results.append(
                self.memories[idx]
            )

        return results

    def save(

        self,

        path="memory_store.pkl"
    ):

        with open(path, "wb") as f:

            pickle.dump(

                self.memories,

                f
            )

    def load(

        self,

        path="memory_store.pkl"
    ):

        if os.path.exists(path):

            with open(path, "rb") as f:

                self.memories = pickle.load(f)