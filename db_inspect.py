# inspect.py

import sqlite3

conn = sqlite3.connect("data/study.db")

print("\nSESSIONS")
for row in conn.execute("SELECT * FROM sessions"):
    print(row)

print("\nEVENTS")
for row in conn.execute("SELECT * FROM events"):
    print(row)