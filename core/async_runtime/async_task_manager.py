import asyncio


class AsyncTaskManager:

    def __init__(self):

        self.tasks = []

    async def create_task(

        self,

        coro
    ):

        task = asyncio.create_task(
            coro
        )

        self.tasks.append(task)

        return task

    async def wait_all(self):

        return await asyncio.gather(
            *self.tasks
        )