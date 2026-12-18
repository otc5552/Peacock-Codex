
class DiffEngine:

    def compare(
        self,
        old_code,
        new_code
    ):

        old_lines = old_code.splitlines()

        new_lines = new_code.splitlines()

        changes = []

        for line in new_lines:

            if line not in old_lines:

                changes.append(line)

        return changes
