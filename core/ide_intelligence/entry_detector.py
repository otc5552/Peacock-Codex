class EntryDetector:

    def detect(

        self,

        files
    ):

        entries = []

        for file in files:

            if (

                "main.py" in file

                or

                "run_" in file

                or

                "app.py" in file
            ):

                entries.append(
                    file
                )

        return entries