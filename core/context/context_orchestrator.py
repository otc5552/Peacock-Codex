
from core.context.file_memory import FileMemory

from core.context.context_ranker import ContextRanker

from core.context.context_window import ContextWindow

from core.context.project_summarizer import ProjectSummarizer

from core.context.retrieval_engine import RetrievalEngine

from core.context.vector_memory import VectorMemory


class ContextOrchestrator:

    def __init__(self):

        self.memory = FileMemory()

        self.ranker = ContextRanker()

        self.window = ContextWindow()

        self.summarizer = ProjectSummarizer()

        self.retrieval = RetrievalEngine()

        self.vector = VectorMemory()

    def build_context(
        self,
        user_input,
        indexed_files
    ):

        ranked = self.ranker.rank(

            user_input,

            [x["path"] for x in indexed_files]
        )

        window = self.window.build(
            ranked
        )

        retrieved = self.retrieval.retrieve(

            user_input,

            indexed_files
        )

        summary = self.summarizer.summarize(
            retrieved
        )

        self.vector.add(summary)

        memory = self.vector.search(
            user_input
        )

        return {

            "window":
            window,

            "summary":
            summary,

            "memory":
            memory
        }
