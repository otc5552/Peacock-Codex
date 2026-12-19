"""اختبارات RAG الخفيف: فهرس مشترك مصرّ، من غير اعتماديات ثقيلة."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("PEACOCK_HOME", tempfile.mkdtemp(prefix="peacock-test-home-"))

from core.cognitive_memory import CognitiveMemorySystem
from core.context.context_ranker import ContextRanker
from core.context.retrieval_engine import RetrievalEngine as ContextRetrieval
from core.rag import ProjectMemory, RetrievalEngine
from core.rag_real import RetrievalPipeline


class RagTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "proj"
        (self.root / "src").mkdir(parents=True)
        (self.root / "src" / "database.py").write_text(
            "def connect_database():\n    return 'sqlite connection'\n", encoding="utf-8")
        (self.root / "src" / "ui.py").write_text(
            "def draw_button():\n    return 'button'\n", encoding="utf-8")
        (self.root / ".venv" / "lib").mkdir(parents=True)
        (self.root / ".venv" / "lib" / "database.py").write_text(
            "database database database connection\n", encoding="utf-8")
        (self.root / "node_modules").mkdir()
        (self.root / "node_modules" / "database.js").write_text(
            "database connection\n", encoding="utf-8")
        self.index = Path(self.tmp.name) / "index.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_index_and_search_shared(self):
        stats = ProjectMemory(self.index).index_project(self.root)
        self.assertEqual(stats["files"], 2)
        results = RetrievalEngine(self.index).search("database connection")
        self.assertTrue(results)
        self.assertEqual(results[0]["path"], "src/database.py")
        self.assertGreater(results[0]["score"], 0)

    def test_no_match_and_empty_index(self):
        self.assertEqual(RetrievalEngine(self.index).search("database"), [])
        ProjectMemory(self.index).index_project(self.root)
        self.assertEqual(RetrievalEngine(self.index).search("zzzznope"), [])
        self.assertEqual(RetrievalEngine(self.index).search(""), [])

    def test_reindex_no_duplicates_or_orphans(self):
        ProjectMemory(self.index).index_project(self.root)
        ProjectMemory(self.index).index_project(self.root)
        results = RetrievalEngine(self.index).search("database connection", limit=10)
        paths = [item["path"] for item in results]
        self.assertEqual(paths.count("src/database.py"), 1)
        (self.root / "src" / "database.py").unlink()
        ProjectMemory(self.index).index_project(self.root)
        self.assertEqual(RetrievalEngine(self.index).search("database connection"), [])

    def test_empty_project(self):
        empty = Path(self.tmp.name) / "empty"
        empty.mkdir()
        stats = ProjectMemory(self.index).index_project(empty)
        self.assertEqual(stats["chunks"], 0)
        self.assertEqual(RetrievalEngine(self.index).search("anything"), [])

    def test_pipeline_wrapper(self):
        pipeline = RetrievalPipeline(self.index)
        pipeline.index_project(self.root)
        results = pipeline.retrieve("draw button")
        self.assertTrue(results)
        self.assertIn("draw_button", results[0])

    def test_arabic_recall(self):
        memory = CognitiveMemorySystem()
        memory.remember("المستخدم مهتم بالبرمجة والذكاء الاصطناعي")
        memory.remember("بيحب الشاي بالنعناع")
        results = memory.recall("برمجة")
        self.assertTrue(results)
        self.assertIn("برمجة", results[0]["text"])


class ContextTest(unittest.TestCase):
    def test_ranker_uses_query_not_main(self):
        files = ["main.py", "database.py", "ui.py"]
        ranked = ContextRanker().rank("database connection", files)
        self.assertEqual(ranked[0][0], "database.py")

    def test_retrieval_rejects_zero_relevance(self):
        files = [
            {"path": "main.py", "content": "print('hi')"},
            {"path": "db.py", "content": "database connection sqlite"},
        ]
        results = ContextRetrieval().retrieve("database", files)
        self.assertEqual([item["path"] for item in results], ["db.py"])


if __name__ == "__main__":
    unittest.main()
