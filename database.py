import sqlite3

def connect_db():
    conn = sqlite3.connect("data.db")
    return conn

def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT,
            caption TEXT
        )
    """)

    conn.commit()
    conn.close()

def insert_data(path, caption):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("INSERT INTO images (path, caption) VALUES (?, ?)", (path, caption))

    conn.commit()
    conn.close()

def clear_history():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM images")
    conn.commit()
    conn.close()

def delete_element(element_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM images WHERE id = ?", (element_id,))
    conn.commit()
    conn.close()