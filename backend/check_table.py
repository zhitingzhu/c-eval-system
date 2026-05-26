import sqlite3

conn = sqlite3.connect('c_eval.db')
cur = conn.cursor()

cur.execute("PRAGMA table_info(report)")
columns = cur.fetchall()
print("=== report 表结构 ===")
for col in columns:
    print(f"列名:{col[1]} 类型:{col[2]}")

conn.close()