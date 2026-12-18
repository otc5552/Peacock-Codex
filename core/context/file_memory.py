
class FileMemory:

    def __init__(self):

        self.memory = {}

    def save(
        self,
        path,
        content
    ):

        self.memory[path] = content

    def get(
        self,
        path
    ):

        return self.memory.get(path)

    def all_files(self):

        return list(
            self.memory.keys()
        )
