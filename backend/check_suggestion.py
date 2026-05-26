import sqlite3
import json

conn = sqlite3.connect('c_eval.db')
cur = conn.cursor()
cur.execute('SELECT lesson_id, ai_suggest FROM report')
rows = cur.fetchall()

for lesson_id, ai_suggest in rows:
    print(f'课时 {lesson_id}:')
    if not ai_suggest:
        print('  ai_suggest为空')
        continue
    
    print(f'  长度: {len(ai_suggest)}')
    print(f'  前100字符: {ai_suggest[:100]}')
    
    try:
        data = json.loads(ai_suggest)
        print(f'  JSON结构: {list(data.keys())}')
        if 'evaluation' in data:
            print(f'  evaluation长度: {len(data["evaluation"])}')
        if 'weak_points' in data:
            print(f'  weak_points数量: {len(data["weak_points"])}')
        if 'top_errors' in data:
            print(f'  top_errors数量: {len(data["top_errors"])}')
        if 'suggestions' in data:
            print(f'  suggestions数量: {len(data["suggestions"])}')
        if '分层建议' in data:
            print(f'  分层建议键: {list(data["分层建议"].keys())}')
    except json.JSONDecodeError as e:
        print(f'  JSON解析失败: {e}')
    
    print()

conn.close()
