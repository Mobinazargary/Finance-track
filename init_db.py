import sqlite3

conn = sqlite3.connect('db.sqlite')
cur = conn.cursor()

cur.execute("""
CREATE TABLE income (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL,
    category TEXT,
    date TEXT,
    note TEXT
)
""")

conn.commit()
conn.close()

print("Database created!")