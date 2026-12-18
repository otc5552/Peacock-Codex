class ContextCompressor:

    def compress(

        self,

        chunks,

        max_chunks=5
    ):

        return chunks[:max_chunks]