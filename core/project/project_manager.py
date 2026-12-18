
from core.project.project_planner import ProjectPlanner

from core.project.project_generator import ProjectGenerator


class ProjectManager:

    def __init__(self):

        self.planner = ProjectPlanner()

        self.generator = ProjectGenerator()

    def build_project(
        self,
        user_input
    ):

        print("\\n🧠 Planning Project...")

        files = self.planner.create_plan(
            user_input
        )

        print("\\n📁 Files:")

        for file in files:

            print(file)

        generated = self.generator.generate_project(

            "generated_project",

            files
        )

        print("\\n🔥 Project Generated")

        return generated
