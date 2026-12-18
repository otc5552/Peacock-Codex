from core.database.database_manager import DatabaseManager


class PersistentMemory:

    def __init__(self):

        self.db = DatabaseManager()

    def save(

        self,

        user_input,

        response
    ):

        self.db.save_memory(

            user_input,

            response
        )

    def load(self):

        return self.db.load_memory()