
class ActionPermissions:

    def __init__(self):

        self.permissions = {

            "write_file": True,

            "delete_file": False,

            "run_terminal": True,

            "build_project": True
        }

    def allowed(
        self,
        action
    ):

        return self.permissions.get(
            action,
            False
        )
