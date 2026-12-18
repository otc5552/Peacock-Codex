
import chromadb


class VectorStore:

    def __init__(self):

        self.client = chromadb.Client()

        try:
            self.collection = self.client.get_or_create_collection(
                name="peacock_memory"
            )
        except Exception as e:
            # If collection exists, try to get it
            try:
                self.collection = self.client.get_collection(
                    name="peacock_memory"
                )
            except:
                # If still fails, create new
                self.collection = self.client.create_collection(
                    name="peacock_memory"
                )

    def add(

        self,

        doc_id,

        embedding,

        text
    ):

        self.collection.add(

            ids=[doc_id],

            embeddings=[embedding],

            documents=[text]
        )

    def search(

        self,

        embedding,

        limit=5
    ):

        return self.collection.query(

            query_embeddings=[embedding],

            n_results=limit
        )
