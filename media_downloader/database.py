import sqlite3
import os

class DatabaseManager:
    def __init__(self, db_name="downloads.db"):
        self.db_name = db_name
        self.init_db()

    def init_db(self):
        """Database aur table create karta hai agar exist nahi karte."""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                filename TEXT NOT NULL,
                status TEXT NOT NULL,
                filepath TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

    def add_record(self, url, filename, status, filepath):
        """Naya download record insert karta hai."""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO history (url, filename, status, filepath)
            VALUES (?, ?, ?, ?)
        ''', (url, filename, status, filepath))
        conn.commit()
        conn.close()

    def get_history(self):
        """Saari history fetch karta hai."""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT url, filename, status, filepath FROM history ORDER BY id DESC')
        records = cursor.fetchall()
        conn.close()
        return records