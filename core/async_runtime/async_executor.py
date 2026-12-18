import asyncio


class AsyncExecutor:

    async def execute(

        self,

        func,

        *args
    ):

        loop = asyncio.get_running_loop()

        result = await loop.run_in_executor(

            None,

            lambda: func(*args)
        )

        return result