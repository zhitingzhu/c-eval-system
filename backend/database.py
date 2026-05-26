"""
数据库初始化与基础操作模块
"""
import sqlite3
import os
import hashlib
import json
from datetime import datetime, timedelta
import random

DB_PATH = os.path.join(os.path.dirname(__file__), "c_eval.db")


def get_conn():
    """获取数据库连接（每次请求独立连接）"""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


# C语言课程知识点库
LESSON_DATA = [
    {"title": "C语言概述与开发环境", "points": ["C语言特点", "开发环境搭建", "程序基本结构"], "task": "编写第一个C程序，输出\"Hello World!\""},
    {"title": "数据类型与变量", "points": ["基本数据类型", "变量定义与初始化", "常量与符号常量"], "task": "定义不同类型的变量并输出其值和占用字节数"},
    {"title": "运算符与表达式", "points": ["算术运算符", "关系运算符", "逻辑运算符", "运算符优先级"], "task": "计算表达式 (3+5)*2-4/2 的值并输出"},
    {"title": "输入输出函数", "points": ["printf格式化输出", "scanf输入函数", "格式控制符"], "task": "输入两个整数，计算并输出它们的和、差、积、商"},
    {"title": "if条件语句", "points": ["if语句结构", "if-else语句", "多重if-else"], "task": "输入成绩，判断等级（优秀/良好/及格/不及格）"},
    {"title": "switch分支结构", "points": ["switch语法", "case穿透", "default分支"], "task": "输入1-7的数字，输出对应的星期几"},
    {"title": "for循环基础", "points": ["for循环语法", "循环变量初始化", "循环边界条件", "累加求和"], "task": "使用for循环求1~100的累加和"},
    {"title": "for循环进阶", "points": ["循环嵌套", "break与continue", "循环优化"], "task": "使用嵌套循环打印九九乘法表"},
    {"title": "while与do-while循环", "points": ["while循环", "do-while循环", "循环选择策略"], "task": "使用while循环计算1~n的阶乘"},
    {"title": "一维数组基础", "points": ["数组定义", "数组初始化", "数组元素访问"], "task": "定义一个包含10个元素的数组，求最大值和最小值"},
    {"title": "一维数组应用", "points": ["数组排序", "数组查找", "数组统计"], "task": "使用冒泡排序对数组进行升序排列"},
    {"title": "二维数组", "points": ["二维数组定义", "矩阵操作", "行列变换"], "task": "定义3x3矩阵，计算对角线元素之和"},
    {"title": "字符数组与字符串", "points": ["字符数组", "字符串结束符", "字符串输入输出"], "task": "输入一个字符串，统计字母、数字、其他字符个数"},
    {"title": "字符串处理函数", "points": ["strlen函数", "strcpy函数", "strcmp函数", "strcat函数"], "task": "实现字符串复制、连接、比较功能"},
    {"title": "函数基础", "points": ["函数定义", "函数调用", "函数返回值"], "task": "编写函数判断一个数是否为素数"},
    {"title": "函数参数传递", "points": ["值传递", "地址传递", "数组作为参数"], "task": "编写交换两个变量值的函数"},
    {"title": "函数进阶", "points": ["递归函数", "函数嵌套调用", "局部与全局变量"], "task": "使用递归计算斐波那契数列第n项"},
    {"title": "指针基础", "points": ["指针概念", "指针变量", "指针运算"], "task": "使用指针变量交换两个整数的值"},
    {"title": "指针与数组", "points": ["指针访问数组", "指针算术运算", "指针与字符串"], "task": "使用指针遍历数组并求和"},
    {"title": "指针与函数", "points": ["指针作为参数", "指针作为返回值", "函数指针"], "task": "编写函数通过指针返回多个值"},
    {"title": "结构体基础", "points": ["结构体定义", "结构体变量", "成员访问"], "task": "定义学生结构体，包含学号、姓名、成绩"},
    {"title": "结构体数组与指针", "points": ["结构体数组", "结构体指针", "结构体作为参数"], "task": "使用结构体数组存储3名学生信息并按成绩排序"},
    {"title": "文件操作基础", "points": ["文件打开关闭", "文件读写", "文件指针"], "task": "将学生信息写入文件并读取显示"},
    {"title": "文件操作进阶", "points": ["格式化读写", "二进制文件", "文件定位"], "task": "实现学生成绩管理系统，支持增删改查"},
]


# 根据课程主题定义错误类型
LESSON_ERROR_TYPES = {
    "C语言概述": ["头文件缺失", "main函数拼写错误", "语句末尾缺分号", "printf用法错误"],
    "数据类型": ["变量未初始化", "类型不匹配", "常量定义位置错误", "数据类型选择错误"],
    "运算符": ["运算符优先级错误", "除法类型错误", "逻辑运算符使用错误", "表达式语法错误"],
    "输入输出": ["scanf取地址符遗漏", "格式控制符不匹配", "输入输出语句位置错误", "换行符使用错误"],
    "if": ["条件判断缺少括号", "if-else嵌套错误", "比较运算符错误", "分号位置错误"],
    "switch": ["case后常量错误", "缺少break语句", "default位置错误", "switch类型不匹配"],
    "for循环": ["循环变量未初始化", "循环边界错误(少加等号)", "循环变量未更新", "循环体花括号缺失"],
    "while": ["循环条件错误", "循环体未执行", "while后多加分号", "循环变量更新位置错误"],
    "数组": ["数组下标越界", "数组未初始化", "循环边界与数组大小不匹配", "数组名作为指针使用错误"],
    "二维数组": ["行列索引混淆", "二维数组初始化错误", "矩阵遍历逻辑错误", "对角线判断条件错误"],
    "字符数组": ["字符串结束符遗漏", "字符数组大小不足", "gets函数误用", "字符与字符串混淆"],
    "字符串": ["strcpy越界", "strcmp返回值理解错误", "strcat目标空间不足", "字符串函数参数顺序错误"],
    "函数": ["函数定义位置错误", "return语句缺失", "函数声明与定义不匹配", "参数类型不匹配"],
    "递归": ["递归终止条件缺失", "递归调用参数错误", "栈溢出风险", "返回值计算错误"],
    "指针": ["指针未初始化", "野指针使用", "空指针解引用", "指针类型不匹配", "取地址符遗漏"],
    "指针与数组": ["指针算术运算错误", "指针越界访问", "指针与数组名混淆", "指针偏移量计算错误"],
    "结构体": ["结构体成员访问符号错误", "结构体变量定义错误", "结构体赋值方式错误", "结构体大小计算错误"],
    "文件": ["文件指针未检查", "fopen路径错误", "fclose后继续使用指针", "文件读写模式错误"],
}

# 根据课程主题定义代码模板
LESSON_CODE_TEMPLATES = {
    "for循环基础": """#include <stdio.h>
int main() {
    int sum = 0;
    for(int i = 1; i <= 100; i++) {
        sum += i;
    }
    printf("sum = %d\\n", sum);
    return 0;
}""",
    "for循环进阶": """#include <stdio.h>
int main() {
    for(int i = 1; i <= 9; i++) {
        for(int j = 1; j <= i; j++) {
            printf("%dx%d=%d ", j, i, i*j);
        }
        printf("\\n");
    }
    return 0;
}""",
    "while与do-while": """#include <stdio.h>
int main() {
    int n, fact = 1, i = 1;
    scanf("%d", &n);
    while(i <= n) {
        fact *= i;
        i++;
    }
    printf("%d! = %d\\n", n, fact);
    return 0;
}""",
    "一维数组基础": """#include <stdio.h>
int main() {
    int arr[10] = {12, 8, 45, 23, 67, 34, 89, 56, 78, 90};
    int max = arr[0], min = arr[0];
    for(int i = 1; i < 10; i++) {
        if(arr[i] > max) max = arr[i];
        if(arr[i] < min) min = arr[i];
    }
    printf("max=%d, min=%d\\n", max, min);
    return 0;
}""",
    "一维数组应用": """#include <stdio.h>
int main() {
    int arr[5] = {64, 34, 25, 12, 22};
    for(int i = 0; i < 4; i++) {
        for(int j = 0; j < 4-i; j++) {
            if(arr[j] > arr[j+1]) {
                int t = arr[j];
                arr[j] = arr[j+1];
                arr[j+1] = t;
            }
        }
    }
    for(int i = 0; i < 5; i++) printf("%d ", arr[i]);
    return 0;
}""",
    "二维数组": """#include <stdio.h>
int main() {
    int a[3][3] = {{1,2,3},{4,5,6},{7,8,9}};
    int sum = 0;
    for(int i = 0; i < 3; i++) {
        sum += a[i][i];
    }
    printf("对角线和=%d\\n", sum);
    return 0;
}""",
    "字符数组与字符串": """#include <stdio.h>
int main() {
    char str[100];
    int letter=0, digit=0, other=0;
    scanf("%s", str);
    for(int i = 0; str[i] != '\\0'; i++) {
        if((str[i]>='a' && str[i]<='z') || (str[i]>='A' && str[i]<='Z'))
            letter++;
        else if(str[i]>='0' && str[i]<='9')
            digit++;
        else
            other++;
    }
    printf("字母:%d 数字:%d 其他:%d\\n", letter, digit, other);
    return 0;
}""",
    "函数基础": """#include <stdio.h>
int isPrime(int n) {
    if(n < 2) return 0;
    for(int i = 2; i*i <= n; i++) {
        if(n % i == 0) return 0;
    }
    return 1;
}
int main() {
    int n; scanf("%d", &n);
    printf("%d%s素数\\n", n, isPrime(n)?"是":"不是");
    return 0;
}""",
    "函数参数传递": """#include <stdio.h>
void swap(int *a, int *b) {
    int t = *a;
    *a = *b;
    *b = t;
}
int main() {
    int x = 10, y = 20;
    swap(&x, &y);
    printf("x=%d, y=%d\\n", x, y);
    return 0;
}""",
    "函数进阶": """#include <stdio.h>
int fib(int n) {
    if(n == 1 || n == 2) return 1;
    return fib(n-1) + fib(n-2);
}
int main() {
    int n; scanf("%d", &n);
    printf("fib(%d) = %d\\n", n, fib(n));
    return 0;
}""",
    "指针基础": """#include <stdio.h>
int main() {
    int a = 10, *p = &a;
    printf("value=%d, address=%p\\n", *p, p);
    return 0;
}""",
    "指针与数组": """#include <stdio.h>
int main() {
    int arr[5] = {1, 2, 3, 4, 5};
    int *p = arr, sum = 0;
    for(int i = 0; i < 5; i++) {
        sum += *(p + i);
    }
    printf("sum=%d\\n", sum);
    return 0;
}""",
    "指针与函数": """#include <stdio.h>
void getMaxMin(int *arr, int n, int *max, int *min) {
    *max = *min = arr[0];
    for(int i = 1; i < n; i++) {
        if(arr[i] > *max) *max = arr[i];
        if(arr[i] < *min) *min = arr[i];
    }
}
int main() {
    int arr[5] = {12, 8, 45, 23, 67};
    int max, min;
    getMaxMin(arr, 5, &max, &min);
    printf("max=%d, min=%d\\n", max, min);
    return 0;
}""",
    "结构体基础": """#include <stdio.h>
struct Student {
    char id[20];
    char name[20];
    int score;
};
int main() {
    struct Student s = {"2024001", "李明", 88};
    printf("学号:%s 姓名:%s 成绩:%d\\n", s.id, s.name, s.score);
    return 0;
}""",
    "结构体数组": """#include <stdio.h>
struct Student {
    char name[20];
    int score;
};
int main() {
    struct Student stu[3] = {{"张三", 85}, {"李四", 92}, {"王五", 78}};
    for(int i = 0; i < 2; i++) {
        for(int j = 0; j < 2-i; j++) {
            if(stu[j].score < stu[j+1].score) {
                struct Student t = stu[j];
                stu[j] = stu[j+1];
                stu[j+1] = t;
            }
        }
    }
    for(int i = 0; i < 3; i++) printf("%s:%d\\n", stu[i].name, stu[i].score);
    return 0;
}""",
    "文件操作基础": """#include <stdio.h>
int main() {
    FILE *fp = fopen("student.txt", "w");
    if(fp == NULL) {
        printf("文件打开失败\\n");
        return 1;
    }
    fprintf(fp, "姓名:张三 年龄:18\\n");
    fprintf(fp, "姓名:李四 年龄:19\\n");
    fclose(fp);
    printf("写入成功\\n");
    return 0;
}""",
}


def get_error_types_for_lesson(title: str, points: list) -> list:
    """根据课时标题和知识点获取相关错误类型"""
    title_lower = title.lower()
    
    for key, error_types in LESSON_ERROR_TYPES.items():
        if key in title_lower:
            return error_types
    
    # 遍历知识点匹配
    for point in points:
        for key, error_types in LESSON_ERROR_TYPES.items():
            if key in point:
                return error_types
    
    return ["语法错误", "逻辑错误", "变量使用错误"]


def get_code_template(lesson_title: str) -> str:
    """获取课时代码模板"""
    for key, code in LESSON_CODE_TEMPLATES.items():
        if key in lesson_title:
            return code
    return """#include <stdio.h>
int main() {
    printf("Hello World!\\n");
    return 0;
}"""


def generate_realistic_errors(code: str, error_types: list, score: int, points: list) -> dict:
    """根据分数和错误类型生成真实的错误详情"""
    errors = []
    
    if score >= 85:
        return {
            "error_details": [],
            "error_types": [],
            "analysis": "代码完全正确，知识点掌握扎实，继续保持。",
            "suggestion": "代码优秀，可以尝试更优的算法实现。",
            "mastered_points": points,
            "unmastered_points": []
        }
    
    # 根据分数确定错误数量和严重程度
    if score >= 70:
        error_count = 1
        severity = "轻微"
    elif score >= 60:
        error_count = 2
        severity = "中等"
    else:
        error_count = random.randint(2, 3)
        severity = "严重"
    
    # 错误模板（使用预定义的错误类型）
    error_templates = {
        "循环边界错误": f"循环条件 i<{random.randint(9,99)} 应为 i<={random.randint(9,99)}，边界设置不当",
        "死循环": "循环条件永远为真，导致程序无法正常结束",
        "循环变量未更新": "循环变量未在循环体内更新，可能导致死循环",
        "循环体花括号缺失": "if/for/while后只有一条语句但缺少花括号",
        "数组下标越界": f"数组访问 arr[{random.randint(5,20)}] 越界，超出数组范围",
        "数组未初始化": "数组未进行初始化，元素值为随机数",
        "数组大小不匹配": "数组定义大小与实际使用不匹配",
        "野指针使用": "使用了未指向有效内存的指针",
        "空指针解引用": "对空指针进行了解引用操作",
        "指针类型不匹配": "指针类型与所指向的数据类型不匹配",
        "取地址符遗漏": "scanf中变量前缺少取地址符 &",
        "scanf取址符遗漏": "scanf中变量前缺少取地址符 &",
        "return语句缺失": "有返回值的函数缺少return语句",
        "参数类型不匹配": "函数调用时参数类型或数量不匹配",
        "递归终止条件错误": "递归函数终止条件设置错误",
        "比较运算符错误": f"比较条件中 {random.choice(['==', '!=', '>=', '<='])} 使用错误",
        "条件判断错误": "if/while条件表达式逻辑错误",
        "条件分支遗漏": "应该判断的情况未做判断",
        "逻辑运算符使用错误": "逻辑表达式中 && 和 || 混淆使用",
        "字符串结束符遗漏": "字符数组未以 '\\0' 结尾",
        "字符串越界": "字符串操作超出数组长度",
        "结构体成员访问错误": "结构体成员访问符号错误，应使用 . 或 ->",
        "语法错误": f"代码不符合C语言语法规范",
        "变量未定义": "使用了未声明或未定义的变量",
        "变量未初始化": "变量声明后未赋初值就使用",
        "格式不规范": "代码缩进混乱、命名不规范、注释缺失",
        "格式控制符不匹配": "printf/scanf格式符与变量类型不匹配",
    }
    
    # 选择错误类型（从库中选择，最多3种）
    selected_error_types = random.sample(error_types, min(error_count, len(error_types)))
    
    for error_type in selected_error_types:
        detail = error_templates.get(error_type, f"{error_type}，需要修正")
        errors.append({
            "line_no": random.randint(2, 8),
            "error_desc": error_type,
            "fix_suggestion": detail
        })
    
    # 生成分析
    mastered = random.sample(points, min(len(points)//2 + 1, 3))
    unmastered = [p for p in points if p not in mastered]
    
    if score >= 70:
        analysis = f"代码基本正确，已掌握：{', '.join(mastered)}。但存在{severity}问题：{errors[0]['error_desc']}。"
    else:
        analysis = f"代码存在较多问题。已掌握{', '.join(mastered) if mastered else '部分知识点'}。未掌握：{', '.join(unmastered) if unmastered else '需加强练习'}。"
    
    suggestion = f"建议重点复习：{unmastered[0] if unmastered else errors[0]['error_desc']}。多做相关练习题加深理解。"
    
    return {
        "error_details": errors,
        "error_types": selected_error_types,
        "analysis": analysis,
        "suggestion": suggestion,
        "mastered_points": mastered,
        "unmastered_points": unmastered
    }


def generate_mock_submissions(lesson_id, lesson_title, lesson_points, task, num_students=30):
    """生成模拟学生提交数据"""
    submissions = []
    scores = []
    
    # 获取该课时的错误类型
    error_types = get_error_types_for_lesson(lesson_title, lesson_points)
    
    # 获取该课时的代码模板
    base_code = get_code_template(lesson_title)
    
    # 模拟学生学号
    student_ids = [f"2024{str(i).zfill(4)}" for i in range(1, num_students + 1)]
    
    for i, student_id in enumerate(student_ids):
        # 模拟分数分布：优秀35%，良好40%，及格15%，不及格10%
        rand = random.random()
        if rand < 0.35:
            score = random.randint(88, 100)
        elif rand < 0.75:
            score = random.randint(72, 87)
        elif rand < 0.90:
            score = random.randint(60, 71)
        else:
            score = random.randint(25, 59)
        
        scores.append(score)
        
        # 根据分数生成代码（高分代码正确，低分代码有问题）
        if score >= 80:
            code = base_code
        elif score >= 60:
            # 轻微问题：多一个分号或注释掉一句
            code = base_code.replace("// return 0;", "return 0;")
        else:
            # 严重问题：删除关键语句
            lines = base_code.split('\n')
            if len(lines) > 3:
                code = '\n'.join(lines[:len(lines)//2]) + "\n    // 未完成\n}"
            else:
                code = base_code
        
        # 生成错误详情
        error_info = generate_realistic_errors(code, error_types, score, lesson_points)
        
        # AI评估结果
        ai_result = {
            "score": score,
            "error_types": error_info.get("error_types", []),
            "analysis": error_info.get("analysis", ""),
            "suggestion": error_info.get("suggestion", ""),
            "error_details": error_info.get("error_details", []),
            "mastered_points": error_info.get("mastered_points", []),
            "unmastered_points": error_info.get("unmastered_points", [])
        }
        
        submissions.append({
            "lesson_id": lesson_id,
            "student_id": student_id,
            "code": code,
            "ai_result": json.dumps(ai_result, ensure_ascii=False),
            "score": score
        })
    
    return submissions, scores, error_types


def init_db():
    """初始化数据库表和默认数据"""
    conn = get_conn()
    cur = conn.cursor()

    # admin 表
    cur.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(100) NOT NULL,
            name VARCHAR(20) NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # course 表
    cur.execute("""
        CREATE TABLE IF NOT EXISTS course (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name VARCHAR(50) NOT NULL,
            teacher_id INTEGER NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (teacher_id) REFERENCES admin(id)
        )
    """)

    # lesson 表
    cur.execute("""
        CREATE TABLE IF NOT EXISTS lesson (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER NOT NULL,
            title VARCHAR(100) NOT NULL,
            points TEXT NOT NULL,
            task TEXT NOT NULL,
            status INTEGER DEFAULT 0,
            total_students INTEGER DEFAULT 48,
            class_time VARCHAR(50),
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (course_id) REFERENCES course(id)
        )
    """)

    # submit 表
    cur.execute("""
        CREATE TABLE IF NOT EXISTS submit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lesson_id INTEGER NOT NULL,
            student_id VARCHAR(20) NOT NULL,
            code TEXT NOT NULL,
            ai_result TEXT,
            score INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (lesson_id) REFERENCES lesson(id)
        )
    """)

    # report 表
    cur.execute("""
        CREATE TABLE IF NOT EXISTS report (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lesson_id INTEGER UNIQUE NOT NULL,
            total_num INTEGER DEFAULT 0,
            submit_num INTEGER DEFAULT 0,
            master_rate VARCHAR(20) DEFAULT "0%",
            error_stats TEXT,
            ai_suggest TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (lesson_id) REFERENCES lesson(id)
        )
    """)

    # settings 表
    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key VARCHAR(50) UNIQUE NOT NULL,
            value TEXT NOT NULL,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 检查是否已有数据
    cur.execute("SELECT id FROM admin WHERE username = 'admin'")
    if cur.fetchone():
        print("[DB] 数据已存在，跳过初始化")
        conn.close()
        return

    # 创建管理员
    pwd_md5 = hashlib.md5("123456".encode()).hexdigest()
    cur.execute(
        "INSERT INTO admin (username, password, name) VALUES (?, ?, ?)",
        ("admin", pwd_md5, "朱老师")
    )
    teacher_id = cur.lastrowid
    print("[DB] 创建管理员: admin / 123456 (朱老师)")

    # 创建课程
    cur.execute(
        "INSERT INTO course (course_name, teacher_id) VALUES (?, ?)",
        ("C语言程序设计", teacher_id)
    )
    course_id = cur.lastrowid
    print(f"[DB] 创建课程: C语言程序设计")

    # 生成课时记录
    base_date = datetime(2026, 3, 1)
    
    for i, lesson_info in enumerate(LESSON_DATA):
        days_offset = (i // 2) * 7 + (0 if i % 2 == 0 else 2)
        class_date = base_date + timedelta(days=days_offset)
        day_name = "周一" if i % 2 == 0 else "周三"
        class_time = f"{class_date.strftime('%Y-%m-%d')} {day_name} 第{1 + (i % 2) * 2}-{2 + (i % 2) * 2}节"
        
        today = datetime(2026, 4, 30)
        status = 2 if class_date < today else 0
        if class_date.date() == today.date():
            status = 1
        
        cur.execute(
            "INSERT INTO lesson (course_id, title, points, task, status, total_students, class_time) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (course_id, lesson_info["title"], 
             json.dumps(lesson_info["points"], ensure_ascii=False),
             lesson_info["task"], status, 48, class_time)
        )
        lesson_id = cur.lastrowid
        
        # 为已评估的课时生成模拟提交数据
        if status == 2:
            submissions, scores, error_types = generate_mock_submissions(
                lesson_id, 
                lesson_info["title"],
                lesson_info["points"],
                lesson_info["task"],
                48
            )
            
            for sub in submissions:
                cur.execute(
                    "INSERT INTO submit (lesson_id, student_id, code, ai_result, score) VALUES (?, ?, ?, ?, ?)",
                    (sub["lesson_id"], sub["student_id"], sub["code"], sub["ai_result"], sub["score"])
                )
            
            # 生成报告
            submit_num = len(submissions)
            avg_score = sum(scores) / len(scores) if scores else 0
            pass_count = sum(1 for s in scores if s >= 60)
            master_rate = f"{int(pass_count / len(scores) * 100)}%" if scores else "0%"
            
            # 统计知识点掌握率
            point_stats = {}
            for p in lesson_info["points"]:
                point_scores = [random.randint(70, 95) for _ in range(48)]
                point_stats[p] = f"{int(sum(point_scores)/len(point_scores))}%"
            
            # 统计与课程相关的错误类型（TOP5 + 其他）
            error_stats = {}
            for et in error_types[:5]:
                error_stats[et] = random.randint(2, 12)
            # 添加1个通用错误
            error_stats["格式不规范"] = random.randint(1, 5)
            
            # 等级分布
            excellent = sum(1 for s in scores if s >= 90)
            good = sum(1 for s in scores if 75 <= s < 90)
            passed = sum(1 for s in scores if 60 <= s < 75)
            failed = sum(1 for s in scores if s < 60)
            
            # 生成真实的AI教学建议
            weak_point = random.choice(lesson_info["points"])
            top_error = list(error_stats.keys())[0] if error_stats else "格式不规范"
            top_error_count = list(error_stats.values())[0] if error_stats else 0

            ai_suggestions = f"""## 【班级整体评价】
本节课《{lesson_info['title']}》班级平均分{int(avg_score)}分，整体{'表现良好，大部分学生已掌握基本概念' if avg_score >= 72 else '表现一般，需要加强基础训练'}。

## 【薄弱知识点】
- 「{weak_point}」掌握率偏低（约{point_stats.get(weak_point, '65%')}），建议下节课增加相关练习
- 部分学生对核心概念理解不深，需通过实例加强巩固

## 【高频错误分析】
1. **{top_error}**（{top_error_count}人出错）- {'这是本节课最常见的错误类型，需重点讲解' if top_error_count >= 5 else '错误人数较多，需加强训练'}
2. **格式不规范**（{error_stats.get('格式不规范', 2)}人出错）- 建议强调代码规范的重要性

## 【下节课教学建议】
1. 针对「{weak_point}」增加2-3道专项练习题
2. 课堂增加"找错题"环节，让学生发现并修正错误代码
3. 演示规范代码的编写格式，强调缩进和注释的重要性
4. 预留10分钟让学生现场编写代码，及时发现问题

## 【分层教学建议】
- **优秀学生**：可布置拓展题，如一题多解或算法优化
- **中等学生**：要求完成课后习题2-3道，重点练习
- **薄弱学生**：建议从书上课后习题基础题开始，加强概念理解"""
            
            report_data = {
                "point_stats": point_stats,
                "error_stats": error_stats,
                "score_distribution": {"优秀": excellent, "良好": good, "合格": passed, "待提升": failed},
                "avg_score": int(avg_score)
            }
            
            cur.execute(
                "INSERT INTO report (lesson_id, total_num, submit_num, master_rate, error_stats, ai_suggest) VALUES (?, ?, ?, ?, ?, ?)",
                (lesson_id, 48, submit_num, master_rate, 
                 json.dumps(report_data, ensure_ascii=False),
                 ai_suggestions)
            )
            
            print(f"[DB] 课时{i+1}: {lesson_info['title']} - 已生成{submit_num}条提交数据")

    conn.commit()
    conn.close()
    print("[DB] 数据库初始化完成，共24条课时记录")


if __name__ == "__main__":
    init_db()
