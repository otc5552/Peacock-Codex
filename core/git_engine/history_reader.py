class HistoryReader:

    def get_history(

        self,

        repo
    ):

        commits = []

        for commit in repo.iter_commits():

            commits.append({

                "message":
                commit.message,

                "author":
                str(commit.author),

                "date":
                str(commit.committed_datetime)
            })

        return commits