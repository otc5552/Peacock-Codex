
class ProjectState:

    def __init__(self):

        self.state = {

            "current_project": None,

            "files": [],

            "errors": [],

            "tasks": []
        }

    def update(
        self,
        key,
        value
    ):

        self.state[key] = value

    def get_state(self):

        return self.state
