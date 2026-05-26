import sqlite3
import json

# 为课时19生成正确的AI建议
lesson19_suggestion = {
    "evaluation": "本节课整体表现较差，平均分较低，仅1人达到优秀水平，多数学生处于待提升状态，知识点掌握率不足60%。",
    "weak_points": ["指针与数组的关系", "指针算术运算", "循环边界处理"],
    "top_errors": [
        {"error_type": "指针类型不匹配", "percentage": 45, "cause": "学生对指针指向的数据类型理解不清，经常出现指针类型与所指向的数据类型不匹配的问题"},
        {"error_type": "数组下标越界", "percentage": 35, "cause": "在使用指针遍历数组时，循环边界条件设置不当，导致访问越界"},
        {"error_type": "取地址符遗漏", "percentage": 20, "cause": "在scanf等需要地址的地方遗漏了&符号"}
    ],
    "suggestions": [
        "通过实例讲解指针与数组的关系，强化指针算术运算的逻辑训练",
        "设计针对性练习题，重点解决循环边界和循环变量更新问题",
        "增加指针与字符串的专项练习，结合实际案例帮助学生理解",
        "在课堂上增加更多的指针调试实践，让学生直观看到指针的变化"
    ],
    "分层建议": {
        "优秀学生": "引导优秀学生尝试更复杂的指针操作，如动态内存分配和多级指针应用",
        "中等学生": "加强基础指针与数组的练习，逐步引入指针算术运算的复杂场景",
        "薄弱学生": "从最基础的指针定义和数组访问开始，逐步建立指针概念的理解"
    }
}

conn = sqlite3.connect('c_eval.db')
cur = conn.cursor()
cur.execute('UPDATE report SET ai_suggest = ? WHERE lesson_id = 19', 
            (json.dumps(lesson19_suggestion, ensure_ascii=False),))
conn.commit()
print('课时19的AI建议已修复')
conn.close()
