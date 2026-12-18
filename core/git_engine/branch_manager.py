class BranchManager:

    def create_branch(

        self,

        repo,

        name
    ):

        repo.git.checkout(
            '-b',
            name
        )

    def switch_branch(

        self,

        repo,

        name
    ):

        repo.git.checkout(
            name
        )