"""
DOCUMENTIQ

SQLite Database
"""

import sqlite3

DB_PATH = "storage/app.db"


def get_connection():

    conn = sqlite3.connect(DB_PATH)

    conn.row_factory = sqlite3.Row

    return conn


def initialize_database():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documents(

        document_id TEXT PRIMARY KEY,

        filename TEXT,

        document_type TEXT,

        folder TEXT,

        summary TEXT,

        fields TEXT,

        tags TEXT,

        embedding_path TEXT,

        created_at TEXT

    )
    """)

    conn.commit()

    conn.close()