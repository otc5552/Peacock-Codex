
class BaseAgent:

    def __init__(
        self,
        name
    ):

        self.name = name

    def think(
        self,
        task
    ):

        return f"{self.name} processed: {task}"
