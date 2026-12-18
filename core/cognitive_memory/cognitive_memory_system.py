from core.cognitive_memory.embedding_engine import EmbeddingEngine

from core.cognitive_memory.vector_memory_store import VectorMemoryStore

from core.cognitive_memory.importance_engine import ImportanceEngine

from core.cognitive_memory.temporal_ranker import TemporalRanker

from core.cognitive_memory.conversation_compressor import ConversationCompressor

from core.cognitive_memory.memory_retriever import MemoryRetriever


class CognitiveMemorySystem:

    def __init__(self):

        self.embedder = EmbeddingEngine()

        self.store = VectorMemoryStore()

        self.importance = ImportanceEngine()

        self.temporal = TemporalRanker()

        self.compressor = ConversationCompressor()

        self.retriever = MemoryRetriever()

    def remember(

        self,

        text
    ):

        embedding = self.embedder.embed(
            text
        )

        score = self.importance.score(
            text
        )

        memory = {

            "text": text,

            "importance": score
        }

        memory = self.temporal.attach_time(
            memory
        )

        self.store.add(

            embedding,

            memory
        )

    def recall(

        self,

        query
    ):

        embedding = self.embedder.embed(
            query
        )

        memories = self.retriever.retrieve(

            self.store,

            embedding
        )

        ranked = self.temporal.rank(
            memories
        )

        return ranked