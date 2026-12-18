
import os

from core.rag.embedding_engine import EmbeddingEngine

from core.rag.chunk_engine import ChunkEngine

from core.rag.vector_store import VectorStore


class ProjectMemory:

    def __init__(self):

        self.embedder = EmbeddingEngine()

        self.chunker = ChunkEngine()

        self.store = VectorStore()

    def index_project(

        self,

        root="."
    ):

        for path, dirs, files in os.walk(root):

            for file in files:

                if file.endswith(".py"):

                    full = os.path.join(
                        path,
                        file
                    )

                    try:

                        with open(

                            full,

                            "r",

                            encoding="utf-8"
                        ) as f:

                            content = f.read()

                        chunks = self.chunker.split(
                            content
                        )

                        for idx, chunk in enumerate(chunks):

                            embedding = self.embedder.embed(
                                chunk
                            )

                            self.store.add(

                                f"{full}_{idx}",

                                embedding,

                                chunk
                            )

                        print(f"✅ Indexed: {full}")

                    except Exception as e:

                        print(e)
