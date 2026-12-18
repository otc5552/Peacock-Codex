
class ContextBuilder:

    def build(
        self,
        user_input,
        memory,
        workspace
    ):

        return f"""
        User Request:
        {user_input}

        Memory:
        {memory}

        Workspace:
        {workspace}
        """
