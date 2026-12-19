import os


def _repo_class():
    try:
        from git import Repo
    except ImportError as exc:
        raise RuntimeError("GitPython مش متسطبة: pip install GitPython") from exc
    return Repo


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

            _repo_class().init(path)

            return True

        return False

    def open_repo(

        self,

        path="."
    ):

        return _repo_class()(path)