import sqlite3
import json
import random
from datetime import datetime, timedelta

# 课程19的知识点
POINTS = ["指针与数组的关系", "指针算术运算", "数组遍历"]

# 编程任务
TASK = "定义数组arr[5]={10,20,30,40,50}，使用指针遍历数组并计算所有元素的和。"

# 中国学生姓名库
FIRST_NAMES = ["伟", "敏", "静", "丽", "强", "磊", "军", "洋", "勇", "艳", "杰", "涛", "明", "超", "秀英", "桂英", "丹", "萍", "华", "红", "玉兰", "玉珍", "莉", "丽丽", "秀兰", "霞", "婷", "颖", "雪", "梅", "兰", "芳", "娟", "英", "敏", "琳", "婷", "欣", "倩", "慧", "妍", "怡", "文", "宇", "浩", "鑫", "博", "晨", "浩然"]
LAST_NAMES = ["王", "李", "张", "刘", "陈", "杨", "黄", "赵", "周", "吴", "徐", "孙", "马", "朱", "胡", "郭", "何", "高", "林", "罗", "郑", "梁", "谢", "宋", "唐", "许", "韩", "冯", "邓", "曹", "彭", "曾", "肖", "田", "董", "袁", "潘", "于", "蒋", "蔡", "余", "杜", "叶", "程", "苏", "魏", "吕", "丁"]

def generate_code(score, has_error=None):
    """根据分数生成不同质量的代码"""
    base_code = '''#include <stdio.h>

int main() {
    int arr[5] = {10, 20, 30, 40, 50};
    int *p;
    int sum = 0;
'''

    if score >= 85:
        # 优秀代码：正确使用指针遍历
        code = base_code + '''    for (p = arr; p < arr + 5; p++) {
        sum += *p;
    }
    printf("Sum = %d\\n", sum);
    return 0;
}'''
    elif score >= 70:
        # 良好代码：基本正确，可能有轻微格式问题
        code = base_code + '''    for(p=arr; p<arr+5; p++) {
        sum+=*p;
    }
    printf("Sum = %d\\n", sum);
    return 0;
}'''
    elif score >= 60:
        # 及格代码：有小错误
        code = base_code + '''    for(p=arr; p<arr+5; p++) {
        sum = sum + *p;
    }
    printf("Sum=%d\\n", sum);
    return 0;
}'''
    else:
        # 待提升代码：有明显错误
        if has_error == "pointer_type":
            code = base_code + '''    int *sum = 0;
    for (p = arr; p < arr + 5; p++) {
        sum = sum + *p;
    }
    printf("Sum = %d\\n", *sum);
    return 0;
}'''
        elif has_error == "off_by_one":
            code = base_code + '''    for (p = arr; p <= arr + 5; p++) {
        sum += *p;
    }
    printf("Sum = %d\\n", sum);
    return 0;
}'''
        elif has_error == "missing_ampersand":
            code = base_code + '''    int sum;
    for (p = arr; p < arr + 5; p++) {
        scanf("%d", p);
        sum += *p;
    }
    printf("Sum = %d\\n", sum);
    return 0;
}'''
        elif has_error == "wrong_pointer":
            code = base_code + '''    int *sum = 0;
    p = arr;
    while (p < arr + 5) {
        *sum += *p;
        p++;
    }
    printf("Sum = %d\\n", *sum);
    return 0;
}'''
        else:
            code = base_code + '''    int *p = arr;
    while (p < arr + 5) {
        sum += *p;
    }
    p++;
    printf("Sum = %d\\n", sum);
    return 0;
}'''
    return code

def generate_ai_result(score, code):
    """根据分数和代码生成AI评估结果"""
    if score >= 85:
        return {
            "score": score,
            "mastered_points": POINTS,
            "unmastered_points": [],
            "error_types": [],
            "analysis": "代码正确，使用指针遍历数组并计算和，逻辑清晰，格式规范。",
            "suggestion": "已掌握本节内容，可尝试更复杂的指针操作。",
            "error_details": []
        }
    elif score >= 70:
        return {
            "score": score,
            "mastered_points": ["指针与数组的关系", "数组遍历"],
            "unmastered_points": ["指针算术运算"],
            "error_types": ["格式不规范"],
            "analysis": "代码基本正确，但格式缩进不规范，代码可读性有待提高。",
            "suggestion": "注意代码规范，保持一致的缩进风格。",
            "error_details": [
                {"line_no": 5, "error_desc": "格式不规范", "fix_suggestion": "在运算符前后添加空格，保持格式一致"}
            ]
        }
    elif score >= 60:
        return {
            "score": score,
            "mastered_points": ["数组遍历"],
            "unmastered_points": ["指针与数组的关系", "指针算术运算"],
            "error_types": ["变量命名不规范"],
            "analysis": "代码逻辑基本正确，但变量命名不够规范，且部分学生混淆了指针和数组的使用。",
            "suggestion": "加强对指针算术运算的理解，多练习指针与数组的关系。",
            "error_details": [
                {"line_no": 4, "error_desc": "格式不规范", "fix_suggestion": "运算符前后添加空格"}
            ]
        }
    else:
        errors = random.choice([
            {"error_types": ["指针类型不匹配"], "analysis": "指针类型与整数类型混淆使用，导致计算错误。"},
            {"error_types": ["数组下标越界"], "analysis": "循环边界设置错误，访问数组时超出了有效范围。"},
            {"error_types": ["取地址符遗漏"], "analysis": "输入函数中遗漏了取地址符，导致数据无法正确读取。"},
            {"error_types": ["野指针使用"], "analysis": "指针未初始化或指向无效内存，导致程序行为不确定。"}
        ])
        return {
            "score": score,
            "mastered_points": [],
            "unmastered_points": POINTS,
            "error_types": errors["error_types"],
            "analysis": errors["analysis"],
            "suggestion": "建议重新学习指针与数组的关系，加强基础概念的理解。",
            "error_details": [
                {"line_no": 4, "error_desc": errors["error_types"][0], "fix_suggestion": "注意指针类型的正确使用"}
            ]
        }

# 分数分布（正态分布，中间多两头少）
# 优秀(90+): 5人, 良好(80-89): 8人, 合格(60-79): 22人, 待提升(<60): 10人
SCORE_DISTRIBUTION = (
    [(random.randint(90, 98), "excellent") for _ in range(5)] +
    [(random.randint(80, 89), "good") for _ in range(8)] +
    [(random.randint(60, 79), "pass") for _ in range(22)] +
    [(random.randint(25, 59), "fail") for _ in range(10)]
)
random.shuffle(SCORE_DISTRIBUTION)

# 生成45位学生数据
students = []
used_names = set()

for i in range(45):
    # 生成不重复的姓名
    while True:
        last_name = random.choice(LAST_NAMES)
        first_name = random.choice(FIRST_NAMES)
        name = last_name + first_name
        if name not in used_names:
            used_names.add(name)
            break

    student_id = f"2024-CS-{19:02d}-{i+1:02d}"
    score, level = SCORE_DISTRIBUTION[i]

    # 选择错误类型
    error_type = None
    if level == "fail":
        error_type = random.choice(["pointer_type", "off_by_one", "missing_ampersand", "wrong_pointer"])

    code = generate_code(score, error_type)
    ai_result = generate_ai_result(score, code)

    # 随机提交时间（上课后30分钟内）
    submit_time = datetime.now() - timedelta(minutes=random.randint(5, 30))

    students.append({
        "student_id": student_id,
        "name": name,
        "code": code,
        "score": score,
        "ai_result": ai_result,
        "submit_time": submit_time.strftime("%Y-%m-%d %H:%M:%S")
    })

# 插入数据库
conn = sqlite3.connect('c_eval.db')
cur = conn.cursor()

for student in students:
    cur.execute('''
        INSERT INTO submit (lesson_id, student_id, code, score, ai_result, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        19,
        student["student_id"],
        student["code"],
        student["score"],
        json.dumps(student["ai_result"], ensure_ascii=False),
        student["submit_time"]
    ))

conn.commit()

# 统计
print(f"已生成 {len(students)} 条学生提交记录")
print(f"总人数: 45, 提交人数: {len(students)}")

# 统计分数分布
dist = {"优秀(90+)": 0, "良好(80-89)": 0, "合格(60-79)": 0, "待提升(<60)": 0}
for s in students:
    if s["score"] >= 90:
        dist["优秀(90+)"] += 1
    elif s["score"] >= 80:
        dist["良好(80-89)"] += 1
    elif s["score"] >= 60:
        dist["合格(60-79)"] += 1
    else:
        dist["待提升(<60)"] += 1

print("分数分布:", dist)

conn.close()
print("完成！")
