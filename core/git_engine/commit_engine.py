class CommitEngine:

    def commit(

        self,

        repo,

        message
    ):

        repo.git.add(all=True)

        repo.index.commit(
            message
        )

        return True