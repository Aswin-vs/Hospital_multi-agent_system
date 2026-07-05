import sqlite3
conn = sqlite3.connect('hospital.db')
res = conn.execute("SELECT payload, timestamp FROM audit_log WHERE action='search_doctors' ORDER BY id DESC LIMIT 5").fetchall()
for row in res:
    print(row)
