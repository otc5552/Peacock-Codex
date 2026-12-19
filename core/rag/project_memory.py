"""فهرسة مشروع في مخزن RAG المشترك، مع تخطي مجلدات البناء والاعتماديات."""
import os
from pathlib import Path

from core.rag.chunk_engine import ChunkEngine
from core.rag.embedding_engine import EmbeddingEngine
from core.rag.vector_store import VectorStore

SKIP_DIRS = {
    ".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build",
    ".deps", ".idea", ".vscode", "outputs", "extracted",
}
INDEX_EXTENSIONS = {
    ".py", ".md", ".txt", ".js", ".jsx", ".ts", ".tsx", ".html", ".css",
    ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg",
}
MAX_FILE_BYTES = 512 * 1024


class ProjectMemory:
    def __init__(self, index_path=None, store=None):
        self.embedder = EmbeddingEngine()
        self.chunker = ChunkEngine()
        self.store = store or VectorStore(index_path)

    def index_project(self, root="."):
        root_path = Path(root or ".").expanduser().resolve()
        documents = []
        files = 0
        if root_path.is_dir():
            for path in sorted(root_path.rglob("*")):
                if any(part in SKIP_DIRS for part in path.relative_to(root_path).parts):
                    continue
                if not path.is_file() or path.suffix.lower() not in INDEX_EXTENSIONS:
                    continue
                try:
                    if path.stat().st_size > MAX_FILE_BYTES:
                        continue
                    content = path.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
                # as_posix عشان المسارات تبقى بنفس الشكل على ويندوز ولينكس
                rel = path.relative_to(root_path).as_posix()
                chunks = self.chunker.split(content)
                if not chunks:
                    continue
                files += 1
                for index, chunk in enumerate(chunks):
                    documents.append({
                        "id": f"{root_path}::{rel}::{index}",
                        "path": rel,
                        "root": str(root_path),
                        "chunk": index,
                        "text": chunk,
                        "terms": self.embedder.embed(chunk),
                    })
        self.store.replace_root(str(root_path), documents)
        return {"root": str(root_path), "files": files, "chunks": len(documents)}
