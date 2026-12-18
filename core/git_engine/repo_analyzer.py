class RepoAnalyzer:

    def analyze(

        self,

        repo
    ):

        return {

            "branches":
            [h.name for h in repo.heads],

            "active_branch":
            repo.active_branch.name
        }