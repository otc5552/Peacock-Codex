from core.rag.chunk_engine import ChunkEngine as _ChunkEngine


class ChunkEngine(_ChunkEngine):
    def chunk(self, text, chunk_size=1200):
        return self.split(text, chunk_size=chunk_size)
