from core.patch_engine.diff_engine import DiffEngine

from core.patch_engine.file_snapshot import FileSnapshot

from core.patch_engine.rollback_engine import RollbackEngine

from core.patch_engine.patch_validator import PatchValidator


class PatchEngine:

    def __init__(self):

        self.diff = DiffEngine()

        self.snapshot = FileSnapshot()

        self.rollbacker = RollbackEngine()

        self.validator = PatchValidator()

    def apply_patch(

        self,

        file,

        new_content
    ):

        with open(

            file,

            "r",

            encoding="utf-8"
        ) as f:

            old_content = f.read()

        backup = self.snapshot.backup(
            file
        )

        diff = self.diff.create_diff(

            old_content,

            new_content
        )

        validation = self.validator.validate_python(
            new_content
        )

        if not validation["valid"]:

            return {

                "success": False,

                "error": validation
            }

        try:

            with open(

                file,

                "w",

                encoding="utf-8"
            ) as f:

                f.write(new_content)

            return {

                "success": True,

                "diff": diff,

                "backup": backup
            }

        except Exception as e:

            self.rollbacker.rollback(

                backup,

                file
            )

            return {

                "success": False,

                "error": str(e)
            }