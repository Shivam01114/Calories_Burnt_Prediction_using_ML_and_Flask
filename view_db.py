import sqlite3

con = sqlite3.connect("metaburn.db")
cur = con.cursor()

print("\n===== USERS =====")
for row in cur.execute("SELECT id, name, email FROM users"):
    print(row)

print("\n===== PREDICTIONS =====")
for row in cur.execute("SELECT user_id, calories, time FROM predictions"):
    print(row)

print("\n===== FEEDBACK =====")
for row in cur.execute("SELECT user_id, message, time FROM feedback"):
    print(row)

con.close()
