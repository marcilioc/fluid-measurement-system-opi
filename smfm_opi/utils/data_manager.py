import sqlite3

class DataManager:
    def __init__(self, db_path='smfm.db'):
        self.connection = sqlite3.connect(db_path)
        self.cursor = self.connection.cursor()
        self.create_table()

    def create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS data (
                id INTEGER PRIMARY KEY,
                scale TEXT,
                timestamp TEXT,
                value REAL
            )
        """)
        self.connection.commit()

    def insert_data(self, scale, timestamp, value):
        self.cursor.execute(
            "INSERT INTO data (scale, timestamp, value) VALUES (?, ?, ?)", (scale, timestamp, value)
            )
        self.connection.commit()

    def fetch_data(self):
        self.cursor.execute("SELECT * FROM data")
        return self.cursor.fetchall()

    def close(self):
        self.connection.close()
