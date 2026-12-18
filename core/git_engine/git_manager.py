from git import Repo

import os


class GitManager:

    def init_repo(

        self,

        path="."
    ):

        if not os.path.exists(

            os.path.join(
                path,
                ".git"
            )
        ):

            Repo.init(path)

            return True

        return False

    def open_repo(

        self,

        path="."
    ):

        return Repo(path)