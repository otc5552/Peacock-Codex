
from core.models.qwen_modes import QwenModes


class ProjectPlanner:

    def __init__(self):

        self.brain = QwenModes()

    def create_plan(
        self,
        user_input
    ):

        prompt = f"""
        Analyze this software project.

        User Request:
        {user_input}

        Return only file names.

        Example:
        main.py
        ui.py
        api.py
        """

        response = self.brain.ask(
            "planner",
            prompt
        )

        lines = response.splitlines()

        files = []

        for line in lines:

            line = line.strip()

            if ".py" in line:

                files.append(
                    line.replace("-", "").strip()
                )

        return files
