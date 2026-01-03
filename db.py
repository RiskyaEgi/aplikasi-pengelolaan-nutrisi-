import sqlite3

DB_NAME = "users.db"

def get_db():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        is_premium INTEGER DEFAULT 0
    )
    """)

    # akun default
    cur.execute("""
    INSERT OR IGNORE INTO users (username, password, is_premium)
    VALUES ('admin', '123', 1)
    """)

    cur.execute("""
    INSERT OR IGNORE INTO users (username, password, is_premium)
    VALUES ('user', '123', 0)
    """)

    conn.commit()
    conn.close()
