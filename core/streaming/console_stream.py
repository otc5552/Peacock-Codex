import time


class ConsoleStream:

    def stream(

        self,

        text,

        delay=0.01
    ):

        for char in text:

            print(

                char,

                end="",

                flush=True
            )

            time.sleep(delay)

        print()