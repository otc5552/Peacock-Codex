
class ActionMemory:

    def __init__(self):

        self.actions = []

    def remember(
        self,
        action
    ):

        self.actions.append(action)

    def recall(self):

        return self.actions
