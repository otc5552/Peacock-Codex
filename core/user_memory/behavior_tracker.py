class BehaviorTracker:

    def __init__(self):

        self.history = []

    def track(

        self,

        user_input
    ):

        self.history.append(
            user_input
        )

    def get_history(self):

        return self.history[-20:]