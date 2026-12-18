import os


def write_file(

    path,

    content
):

    with open(

        path,

        "w",

        encoding="utf-8"
    ) as f:

        f.write(content)

    return True


def read_file(
    path
):

    with open(

        path,

        "r",

        encoding="utf-8"
    ) as f:

        return f.read()


def list_files(

    root="."
):

    files = []

    for path, dirs, names in os.walk(root):

        for file in names:

            files.append(

                os.path.join(
                    path,
                    file
                )
            )

    return files


class FileTools:

    def write(

        self,

        path,

        content
    ):

        return write_file(
            path,
            content
        )

    def read(
        self,
        path
    ):

        return read_file(
            path
        )

    def list_files(

        self,

        root="."
    ):

        return list_files(
            root
        )