import os

from core.rag_real.chunk_engine import ChunkEngine

from core.rag_real.embedding_engine import EmbeddingEngine

from core.rag_real.vector_store import VectorStore

from core.rag_real.semantic_search import SemanticSearch

from core.rag_real.context_ranker import ContextRanker


class RetrievalPipeline:

    def __init__(self):

        self.chunker = ChunkEngine()

        self.embedder = EmbeddingEngine()

        self.store = VectorStore()

        self.searcher = SemanticSearch()

        self.ranker = ContextRanker()

    def index_project(

        self,

        root="."
    ):

        chunks = []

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

                        file_chunks = self.chunker.chunk(
                            content
                        )

                        chunks.extend(
                            file_chunks
                        )

                    except:

                        pass

        embeddings = self.embedder.embed(
            chunks
        )

        self.store.build(

            embeddings,

            chunks
        )

    def retrieve(

        self,

        query
    ):

        results = self.searcher.search(

            self.store,

            self.embedder,

            query
        )

        ranked = self.ranker.rank(
            results
        )

        return ranked