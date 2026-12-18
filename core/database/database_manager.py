import sqlite3


class DatabaseManager:

    def __init__(self):

        self.conn = sqlite3.connect(
            "peacock.db"
        )

        self.cursor = self.conn.cursor()

        self.setup()

    def setup(self):

        self.cursor.execute("""

        CREATE TABLE IF NOT EXISTS memory (

            id INTEGER PRIMARY KEY,

            user_input TEXT,

            response TEXT
        )

        """)

        self.cursor.execute("""

        CREATE TABLE IF NOT EXISTS projects (

            id INTEGER PRIMARY KEY,

            name TEXT,

            path TEXT
        )

        """)

        self.conn.commit()

    def save_memory(

        self,

        user_input,

        response
    ):

        self.cursor.execute(

            """

            INSERT INTO memory (

                user_input,

                response

            )

            VALUES (?, ?)

            """,

            (

                user_input,

                response
            )
        )

        self.conn.commit()

    def load_memory(self):

        self.cursor.execute(

            "SELECT * FROM memory"
        )

        return self.cursor.fetchall()