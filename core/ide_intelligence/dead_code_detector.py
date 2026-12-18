class DeadCodeDetector:

    def detect(

        self,

        files
    ):

        dead = []

        for file in files:

            if "old" in file.lower():

                dead.append(file)

        return dead