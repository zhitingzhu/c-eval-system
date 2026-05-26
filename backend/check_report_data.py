import sqlite3
import json

conn = sqlite3.connect('c_eval.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# 检查课时19的报告数据
cur.execute('SELECT * FROM report WHERE lesson_id=19')
row = cur.fetchone()

if row:
    print('=== 报告数据 ===')
    print('id:', row['id'])
    print('lesson_id:', row['lesson_id'])
    print('total_num:', row['total_num'])
    print('submit_num:', row['submit_num'])
    print('master_rate:', row['master_rate'])
    print('\n=== error_stats ===')
    if row['error_stats']:
        try:
            error_stats = json.loads(row['error_stats'])
            print(json.dumps(error_stats, ensure_ascii=False, indent=2))
        except:
            print('error_stats不是有效JSON:', row['error_stats'])
    else:
        print('error_stats为空')
    
    print('\n=== ai_suggest ===')
    if row['ai_suggest']:
        try:
            ai_suggest = json.loads(row['ai_suggest'])
            print('JSON结构:', list(ai_suggest.keys()))
        except:
            print('ai_suggest不是有效JSON')
    else:
        print('ai_suggest为空')
else:
    print('课时19没有报告数据')

conn.close()
