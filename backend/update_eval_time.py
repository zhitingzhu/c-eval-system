import sqlite3

conn = sqlite3.connect('c_eval.db')
cur = conn.cursor()

# 获取所有已评估的课时及其上课时间
cur.execute('SELECT l.id, l.class_time FROM lesson l WHERE l.status >= 2')
lessons = cur.fetchall()

updated_count = 0
for lesson_id, class_time in lessons:
    # 提取日期部分（格式：2026-03-01 周一 第1-2节 -> 2026-03-01）
    date_part = class_time.split(' ')[0]
    # 更新report表的created_at字段
    cur.execute('UPDATE report SET created_at = ? WHERE lesson_id = ?', 
                (date_part, lesson_id))
    updated_count += 1
    print(f'课时 {lesson_id}: {class_time} -> 评估时间更新为 {date_part}')

conn.commit()
print(f'\n已更新 {updated_count} 个课时的评估时间')
conn.close()
