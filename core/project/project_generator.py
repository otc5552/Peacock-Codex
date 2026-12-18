
import os

from core.models.qwen_modes import QwenModes

from core.validators.code_validator import CodeValidator


class ProjectGenerator:

    def __init__(self):

        self.brain = QwenModes()

        self.validator = CodeValidator()

    def generate_project(
        self,
        project_name,
        files
    ):

        project_path = f"workspace/{project_name}"

        os.makedirs(
            project_path,
            exist_ok=True
        )

        generated_files = []

        for file in files:

            print(f"\\n🧠 Generating: {file}")

            prompt = f"""
            Generate complete code for:

            {file}

            The project is:
            {project_name}

            Return code only.
            """

            code = self.brain.ask(
                "coder",
                prompt
            )

            validation = self.validator.validate_python(
                code
            )

            if validation["valid"]:

                full_path = f"{project_path}/{file}"

                with open(
                    full_path,
                    "w",
                    encoding="utf-8"
                ) as f:

                    f.write(code)

                generated_files.append(
                    full_path
                )

                print(f"✅ Saved: {full_path}")

            else:

                print(f"❌ Invalid: {file}")
                print(validation)

        return generated_files
