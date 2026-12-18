class CrossFileEditor:

    def apply(

        self,

        files,

        old,

        new
    ):

        updated = []

        for file in files:

            try:

                with open(

                    file,

                    "r",

                    encoding="utf-8"
                ) as f:

                    content = f.read()

                content = content.replace(
                    old,
                    new
                )

                with open(

                    file,

                    "w",

                    encoding="utf-8"
                ) as f:

                    f.write(content)

                updated.append(file)

            except:

                pass

        return updated