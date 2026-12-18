from core.context_intelligence.context_chunker import ContextChunker

from core.context_intelligence.relevance_scorer import RelevanceScorer

from core.context_intelligence.context_compressor import ContextCompressor

from core.context_intelligence.memory_ranker import MemoryRanker

from core.context_intelligence.summary_engine import SummaryEngine

from core.context_intelligence.token_budget_manager import TokenBudgetManager


class SmartContextBuilder:

    def __init__(self):

        self.chunker = ContextChunker()

        self.scorer = RelevanceScorer()

        self.compressor = ContextCompressor()

        self.ranker = MemoryRanker()

        self.summary = SummaryEngine()

        self.budget = TokenBudgetManager()

    def build(

        self,

        query,

        documents
    ):

        scored = []

        for doc in documents:

            chunks = self.chunker.split(
                doc
            )

            for chunk in chunks:

                score = self.scorer.score(

                    query,

                    chunk
                )

                scored.append(

                    (

                        score,

                        chunk
                    )
                )

        scored.sort(

            key=lambda x: x[0],

            reverse=True
        )

        ranked = [

            chunk

            for score, chunk in scored
        ]

        compressed = self.compressor.compress(
            ranked
        )

        limited = self.budget.limit(
            compressed
        )

        summaries = []

        for chunk in limited:

            summaries.append(

                self.summary.summarize(
                    chunk
                )
            )

        return summaries