"""خط استرجاع متوافق مع الواجهة القديمة، فوق فهرس core.rag المشترك."""
from core.rag.project_memory import ProjectMemory
from core.rag.retrieval_engine import RetrievalEngine


class RetrievalPipeline:
    def __init__(self, index_path=None):
        self.memory = ProjectMemory(index_path)
        self.retriever = RetrievalEngine(index_path)

    def index_project(self, root="."):
        return self.memory.index_project(root)

    def retrieve(self, query, limit=5):
        return [item["text"] for item in self.retriever.search(query, limit=limit)]

    def retrieve_detailed(self, query, limit=5):
        return self.retriever.search(query, limit=limit)
