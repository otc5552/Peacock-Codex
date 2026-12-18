import os


class ReferenceFinder:

    def find(

        self,

        root,

        symbol
    ):

        refs = []

        for path, dirs, files in os.walk(root):

            for file in files:

                if file.endswith(".py"):

                    full = os.path.join(
                        path,
                        file
                    )

                    try:

                        with open(

                            full,

                            "r",

                            encoding="utf-8"
                        ) as f:

                            content = f.read()

                        if symbol in content:

                            refs.append(full)

                    except:

                        pass

        return refs