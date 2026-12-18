import asyncio


class AsyncStreamer:

    async def stream(

        self,

        text
    ):

        for char in text:

            print(
                char,
                end="",
                flush=True
            )

            await asyncio.sleep(
                0.01
            )

        print()