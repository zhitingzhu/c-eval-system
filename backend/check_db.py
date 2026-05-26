import sqlite3

conn = sqlite3.connect('c_eval.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("=== 课时列表 ===")
cur.execute('SELECT id, title, status, total_students FROM lesson')
for r in cur.fetchall():
    print(f"ID:{r['id']} 标题:{r['title']} 状态:{r['status']} 学生数:{r['total_students']}")

print("\n=== 报告列表 ===")
cur.execute('SELECT lesson_id, ai_suggest FROM report')
for r in cur.fetchall():
    print(f"课时ID:{r['lesson_id']} 建议预览:{r['ai_suggest'][:100]}...")

print("\n=== 提交记录 ===")
cur.execute('SELECT lesson_id, COUNT(*) as cnt FROM submit GROUP BY lesson_id')
for r in cur.fetchall():
    print(f"课时ID:{r['lesson_id']} 提交数:{r['cnt']}")

conn.close()