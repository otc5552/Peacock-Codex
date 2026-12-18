class DiffTracker:

    def get_diff(

        self,

        repo
    ):

        return repo.git.diff()