
import os


class ReactBuilder:

    def create_project(
        self,
        name="react_app"
    ):

        os.system(

            f"npm create vite@latest {name} -- --template react"

        )

        return {
            "success": True,
            "project": name
        }
