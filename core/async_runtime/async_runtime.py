import asyncio

from core.async_runtime.async_queue import AsyncQueue

from core.async_runtime.async_task_manager import AsyncTaskManager

from core.async_runtime.async_executor import AsyncExecutor

from core.async_runtime.async_streamer import AsyncStreamer


class AsyncRuntime:

    def __init__(self):

        self.queue = AsyncQueue()

        self.manager = AsyncTaskManager()

        self.executor = AsyncExecutor()

        self.streamer = AsyncStreamer()

    async def run_parallel(

        self,

        functions
    ):

        tasks = []

        for func, args in functions:

            task = asyncio.create_task(

                self.executor.execute(
                    func,
                    *args
                )
            )

            tasks.append(task)

        results = await asyncio.gather(
            *tasks
        )

        return results

    async def stream_text(

        self,

        text
    ):

        await self.streamer.stream(
            text
        )