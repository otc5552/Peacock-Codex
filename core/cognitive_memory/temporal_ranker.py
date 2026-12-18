import time


class TemporalRanker:

    def attach_time(

        self,

        memory
    ):

        memory["timestamp"] = time.time()

        return memory

    def rank(

        self,

        memories
    ):

        return sorted(

            memories,

            key=lambda x: x.get(
                "timestamp",
                0
            ),

            reverse=True
        )