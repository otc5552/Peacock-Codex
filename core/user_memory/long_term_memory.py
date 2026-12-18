import json

import os


class LongTermMemory:

    def __init__(self):

        self.path = "user_memory.json"

        if not os.path.exists(
            self.path
        ):

            with open(

                self.path,

                "w"
            ) as f:

                json.dump({}, f)

    def save(

        self,

        data
    ):

        with open(

            self.path,

            "w",

            encoding="utf-8"
        ) as f:

            json.dump(

                data,

                f,

                ensure_ascii=False,

                indent=4
            )

    def load(self):

        with open(

            self.path,

            "r",

            encoding="utf-8"
        ) as f:

            return json.load(f)