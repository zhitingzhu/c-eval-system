import sqlite3
import json

# 为课时19生成正确的AI建议
lesson19_suggestion = {
    "evaluation": "本节课整体表现较差，平均分38分。大部分学生未能掌握指针与数组的核心概念，尤其是指针与字符串的关联性。",
    "weak_points": ["指针与数组关系", "指针与字符串", "循环边界条件"],
    "top_errors": [
        {"error_type": "指针类型不匹配", "percentage": 55, "cause": "指针类型与所指向的数据类型不匹配"},
        {"error_type": "数组下标越界", "percentage": 30, "cause": "使用指针遍历数组时循环边界设置不当"},
        {"error_type": "取地址符遗漏", "percentage": 15, "cause": "scanf中变量前缺少取地址符&"}
    ],
    "suggestions": [
        "加强指针与数组关系的讲解，结合实例演示指针的移动过程",
        "增加针对循环结构的练习题，强化边界条件分析能力",
        "通过对比方式讲解指针与字符串的关系，加深理解",
        "增加更多指针调试实践，让学生直观看到指针的变化"
    ],
    "分层建议": {
        "优秀学生": "引导优秀学生尝试更复杂的指针操作，如动态内存分配和多级指针应用",
        "中等学生": "加强基础指针与数组的练习，逐步引入指针算术运算",
        "薄弱学生": "从最基础的指针定义和数组访问开始，逐步建立指针概念"
    }
}

conn = sqlite3.connect('c_eval.db')
cur = conn.cursor()
cur.execute('UPDATE report SET ai_suggest = ? WHERE lesson_id = 19', 
            (json.dumps(lesson19_suggestion, ensure_ascii=False),))
conn.commit()
print('课时19的AI建议已修复')
conn.close()
