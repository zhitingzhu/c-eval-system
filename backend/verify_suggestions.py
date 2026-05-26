import sqlite3
import json

conn = sqlite3.connect('c_eval.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("=== AI教学建议示例 ===")
cur.execute('SELECT r.ai_suggest, l.title FROM report r JOIN lesson l ON r.lesson_id = l.id LIMIT 3')
for row in cur.fetchall():
    title = row['title']
    suggest = json.loads(row['ai_suggest'])
    
    print(f"\n【{title}】")
    print(f"整体评估：{suggest['evaluation']}")
    print(f"薄弱知识点：{', '.join(suggest['weak_points'])}")
    print("高频错误：")
    for error in suggest['top_errors']:
        print(f"  - {error['error_type']}（{error['percentage']}%）：{error['cause']}")
    print("教学建议：")
    for i, s in enumerate(suggest['suggestions'], 1):
        print(f"  {i}. {s}")
    print("分层建议：")
    for level, advice in suggest['分层建议'].items():
        print(f"  {level}：{advice}")
    print("-" * 50)

conn.close()