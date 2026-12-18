import shutil

import os


class FileSnapshot:

    def backup(

        self,

        file
    ):

        backup_dir = ".snapshots"

        os.makedirs(

            backup_dir,

            exist_ok=True
        )

        name = os.path.basename(
            file
        )

        backup_path = os.path.join(

            backup_dir,

            name + ".bak"
        )

        shutil.copyfile(

            file,

            backup_path
        )

        return backup_path