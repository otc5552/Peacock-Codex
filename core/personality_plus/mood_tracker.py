class MoodTracker:

    def __init__(self):

        self.history = []

    def update(

        self,

        emotion
    ):

        self.history.append(
            emotion
        )

    def current(self):

        if not self.history:

            return "neutral"

        return self.history[-1]