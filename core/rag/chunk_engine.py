"""تقسيم النص لقطع مترابطة على حدود الأسطر."""


class ChunkEngine:
    def split(self, text, chunk_size=1200, overlap_lines=2):
        text = str(text or "")
        if not text.strip():
            return []
        lines = text.splitlines()
        chunks = []
        current = []
        size = 0
        for line in lines:
            if current and size + len(line) + 1 > chunk_size:
                chunks.append("\n".join(current).strip())
                current = current[-overlap_lines:] if overlap_lines else []
                size = sum(len(item) + 1 for item in current)
            current.append(line)
            size += len(line) + 1
        if current:
            tail = "\n".join(current).strip()
            if tail and (not chunks or tail != chunks[-1]):
                chunks.append(tail)
        return [chunk for chunk in chunks if chunk]
