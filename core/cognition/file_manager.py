import os


class FileManager:

    def save_code(
        self,
        filename,
        code
    ):

        os.makedirs(
            "generated",
            exist_ok=True
        )

        path = f"generated/{filename}"

        with open(
            path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(code)

        return path