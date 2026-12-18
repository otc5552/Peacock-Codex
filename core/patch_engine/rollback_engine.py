import shutil


class RollbackEngine:

    def rollback(

        self,

        backup,

        target
    ):

        shutil.copyfile(

            backup,

            target
        )

        return True