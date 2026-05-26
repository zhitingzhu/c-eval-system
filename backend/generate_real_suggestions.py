import sqlite3
import json

conn = sqlite3.connect('c_eval.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

suggestion_templates = {
    "C语言概述与开发环境": {
        "evaluation": "本节课整体表现中等，平均分74分。大部分学生已掌握C语言基本概念，但开发环境配置仍有部分同学存在困难。",
        "weak_points": ["开发环境搭建", "程序基本结构"],
        "top_errors": [
            {"error_type": "头文件缺失", "percentage": 35, "cause": "学生对标准库头文件不熟悉"},
            {"error_type": "main函数拼写错误", "percentage": 25, "cause": "关键字记忆不牢固"},
            {"error_type": "语句末尾缺分号", "percentage": 20, "cause": "语法习惯尚未养成"}
        ],
        "suggestions": [
            "建议演示Dev-C++/VS Code环境配置全过程",
            "强化main函数结构讲解",
            "增加简单程序的上机练习时间",
            "强调语句结束分号的重要性"
        ],
        "分层建议": {
            "优秀学生": "建议尝试配置不同编译器，了解编译过程",
            "中等学生": "复习头文件作用，多做基础程序练习",
            "薄弱学生": "从最简单的Hello World开始，逐步熟悉开发环境"
        }
    },
    "数据类型与变量": {
        "evaluation": "本节课整体表现良好，平均分80分。大部分学生掌握了基本数据类型，但变量初始化问题较为突出。",
        "weak_points": ["变量定义与初始化", "常量与符号常量"],
        "top_errors": [
            {"error_type": "变量未初始化", "percentage": 40, "cause": "对变量生命周期理解不足"},
            {"error_type": "类型不匹配", "percentage": 28, "cause": "数据类型概念混淆"},
            {"error_type": "数据类型选择错误", "percentage": 15, "cause": "对各类型适用场景不清晰"}
        ],
        "suggestions": [
            "重点讲解变量初始化的重要性",
            "增加类型转换的练习",
            "对比各数据类型的存储范围和适用场景",
            "引入调试方法观察变量值变化"
        ],
        "分层建议": {
            "优秀学生": "尝试使用typedef定义自定义类型",
            "中等学生": "加强变量初始化练习，养成良好编程习惯",
            "薄弱学生": "复习基本数据类型，多做变量声明和赋值练习"
        }
    },
    "运算符与表达式": {
        "evaluation": "本节课整体表现良好，平均分79分。算术运算符掌握较好，但逻辑运算符和运算符优先级是难点。",
        "weak_points": ["运算符优先级", "逻辑运算符"],
        "top_errors": [
            {"error_type": "运算符优先级错误", "percentage": 38, "cause": "对优先级规则记忆不牢"},
            {"error_type": "除法类型错误", "percentage": 25, "cause": "整数除法与浮点除法混淆"},
            {"error_type": "逻辑运算符使用错误", "percentage": 22, "cause": "&&与||的区别理解不深"}
        ],
        "suggestions": [
            "用表格形式总结运算符优先级",
            "通过实例对比整数除法和浮点除法",
            "增加逻辑表达式的专项练习",
            "强调括号在表达式中的作用"
        ],
        "分层建议": {
            "优秀学生": "尝试复杂表达式的优化",
            "中等学生": "加强运算符优先级练习",
            "薄弱学生": "从简单表达式开始，逐步增加复杂度"
        }
    },
    "输入输出函数": {
        "evaluation": "本节课整体表现中等，平均分76分。printf掌握较好，但scanf的取址符问题突出。",
        "weak_points": ["scanf输入函数", "格式控制符"],
        "top_errors": [
            {"error_type": "scanf取址符遗漏", "percentage": 45, "cause": "对变量地址概念理解不清"},
            {"error_type": "格式控制符不匹配", "percentage": 30, "cause": "格式符与类型对应关系不熟悉"},
            {"error_type": "输入输出语句位置错误", "percentage": 15, "cause": "程序执行流程理解不足"}
        ],
        "suggestions": [
            "重点讲解scanf中取地址符的作用",
            "制作格式控制符对照表",
            "增加输入输出综合练习",
            "强调程序执行顺序的重要性"
        ],
        "分层建议": {
            "优秀学生": "尝试格式化输出的对齐和精度控制",
            "中等学生": "加强scanf练习，注意取地址符",
            "薄弱学生": "从简单的输入输出开始，逐步熟悉"
        }
    },
    "if条件语句": {
        "evaluation": "本节课整体表现良好，平均分77分。if语句结构掌握较好，但嵌套if-else是难点。",
        "weak_points": ["多重if-else", "if-else语句"],
        "top_errors": [
            {"error_type": "条件判断缺少括号", "percentage": 32, "cause": "语法规范意识不足"},
            {"error_type": "if-else嵌套错误", "percentage": 28, "cause": "逻辑结构理解不清"},
            {"error_type": "比较运算符错误", "percentage": 20, "cause": "==与=混淆"}
        ],
        "suggestions": [
            "强调条件表达式必须用括号括起来",
            "通过流程图讲解嵌套结构",
            "对比=与==的区别",
            "增加条件判断的专项练习"
        ],
        "分层建议": {
            "优秀学生": "尝试使用三目运算符简化条件判断",
            "中等学生": "加强嵌套if-else练习",
            "薄弱学生": "从简单的if语句开始，理解条件判断逻辑"
        }
    },
    "switch分支结构": {
        "evaluation": "本节课整体表现良好，平均分79分。switch语法掌握较好，但break和default的使用仍需加强。",
        "weak_points": ["case穿透", "default分支"],
        "top_errors": [
            {"error_type": "缺少break语句", "percentage": 42, "cause": "对case穿透机制理解不足"},
            {"error_type": "default位置错误", "percentage": 25, "cause": "对default作用认识不清"},
            {"error_type": "switch类型不匹配", "percentage": 18, "cause": "表达式类型要求不了解"}
        ],
        "suggestions": [
            "重点讲解case穿透的概念和break的作用",
            "演示default分支的位置影响",
            "强调switch表达式必须是整型",
            "增加switch与if-else的对比练习"
        ],
        "分层建议": {
            "优秀学生": "尝试使用switch实现菜单程序",
            "中等学生": "加强break语句的使用练习",
            "薄弱学生": "复习switch基本语法，理解每个case的执行流程"
        }
    },
    "for循环基础": {
        "evaluation": "本节课整体表现良好，平均分82分。for循环语法掌握较好，是目前掌握最好的章节之一。",
        "weak_points": ["循环边界条件", "累加求和"],
        "top_errors": [
            {"error_type": "循环变量未初始化", "percentage": 25, "cause": "初始化步骤被忽略"},
            {"error_type": "循环边界错误", "percentage": 22, "cause": "<与<=的区别理解不清"},
            {"error_type": "循环变量未更新", "percentage": 18, "cause": "迭代步骤遗漏"}
        ],
        "suggestions": [
            "强调for循环三部分的含义",
            "通过实例对比<与<=的边界差异",
            "增加累加求和的练习",
            "介绍循环不变式的概念"
        ],
        "分层建议": {
            "优秀学生": "尝试循环优化技巧",
            "中等学生": "加强循环边界条件的练习",
            "薄弱学生": "从简单的计数循环开始，逐步理解循环结构"
        }
    },
    "for循环进阶": {
        "evaluation": "本节课整体表现良好，平均分81分。循环嵌套是主要难点，需要更多练习。",
        "weak_points": ["循环嵌套", "循环优化"],
        "top_errors": [
            {"error_type": "循环变量未更新", "percentage": 30, "cause": "嵌套循环中变量更新容易遗漏"},
            {"error_type": "循环边界与数组大小不匹配", "percentage": 28, "cause": "边界条件判断不准确"},
            {"error_type": "循环体花括号缺失", "percentage": 20, "cause": "语法规范意识不足"}
        ],
        "suggestions": [
            "通过九九乘法表详细讲解嵌套循环",
            "强调花括号在复合语句中的作用",
            "增加矩阵操作的练习",
            "介绍常见的循环优化方法"
        ],
        "分层建议": {
            "优秀学生": "尝试实现冒泡排序、选择排序等算法",
            "中等学生": "加强嵌套循环练习，注意变量更新",
            "薄弱学生": "从简单的双重循环开始，理解外层和内层循环的关系"
        }
    },
    "while与do-while循环": {
        "evaluation": "本节课整体表现中等，平均分76分。while循环掌握较好，但do-while的特点理解不足。",
        "weak_points": ["do-while循环", "循环选择策略"],
        "top_errors": [
            {"error_type": "while后多加分号", "percentage": 35, "cause": "语法习惯问题"},
            {"error_type": "循环条件错误", "percentage": 28, "cause": "循环逻辑理解不清"},
            {"error_type": "循环变量更新位置错误", "percentage": 20, "cause": "执行顺序理解不足"}
        ],
        "suggestions": [
            "对比while和do-while的执行流程差异",
            "强调while后不应加分号",
            "通过实例讲解循环选择策略",
            "增加循环类型选择的练习"
        ],
        "分层建议": {
            "优秀学生": "分析不同循环结构的适用场景",
            "中等学生": "加强do-while循环练习",
            "薄弱学生": "理解while循环的基本结构，逐步掌握do-while"
        }
    },
    "一维数组基础": {
        "evaluation": "本节课整体表现中等，平均分76分。数组定义掌握较好，但数组访问容易出错。",
        "weak_points": ["数组元素访问", "数组初始化"],
        "top_errors": [
            {"error_type": "数组下标越界", "percentage": 40, "cause": "对数组索引范围理解不清"},
            {"error_type": "数组未初始化", "percentage": 28, "cause": "初始化意识不足"},
            {"error_type": "数组大小不匹配", "percentage": 18, "cause": "数组定义与使用不一致"}
        ],
        "suggestions": [
            "强调数组下标从0开始",
            "演示数组越界的后果",
            "增加数组初始化的练习",
            "引入边界检查的概念"
        ],
        "分层建议": {
            "优秀学生": "尝试动态数组的概念",
            "中等学生": "加强数组访问练习，注意边界",
            "薄弱学生": "从简单的数组遍历开始，理解下标含义"
        }
    },
    "一维数组应用": {
        "evaluation": "本节课整体表现良好，平均分78分。数组排序是主要难点，需要加强练习。",
        "weak_points": ["数组排序", "数组查找"],
        "top_errors": [
            {"error_type": "数组下标越界", "percentage": 35, "cause": "排序算法中边界处理不当"},
            {"error_type": "循环边界与数组大小不匹配", "percentage": 28, "cause": "算法逻辑理解不足"},
            {"error_type": "数组名作为指针使用错误", "percentage": 20, "cause": "数组与指针关系理解不清"}
        ],
        "suggestions": [
            "详细讲解冒泡排序的每一步过程",
            "对比不同排序算法的效率",
            "增加数组查找的练习",
            "介绍数组作为函数参数的传递方式"
        ],
        "分层建议": {
            "优秀学生": "尝试实现选择排序、插入排序",
            "中等学生": "加强冒泡排序练习，理解算法逻辑",
            "薄弱学生": "复习数组基本操作，再学习排序算法"
        }
    },
    "二维数组": {
        "evaluation": "本节课整体表现良好，平均分81分。二维数组定义掌握较好，但矩阵操作仍有难度。",
        "weak_points": ["矩阵操作", "行列变换"],
        "top_errors": [
            {"error_type": "行列索引混淆", "percentage": 32, "cause": "二维数组访问方式不熟悉"},
            {"error_type": "二维数组初始化错误", "percentage": 28, "cause": "初始化语法较复杂"},
            {"error_type": "对角线判断条件错误", "percentage": 20, "cause": "行列关系理解不足"}
        ],
        "suggestions": [
            "强调二维数组的行优先存储",
            "通过矩阵实例讲解行列访问",
            "增加矩阵转置、对角线求和等练习",
            "对比一维数组和二维数组的差异"
        ],
        "分层建议": {
            "优秀学生": "尝试矩阵乘法实现",
            "中等学生": "加强矩阵遍历练习",
            "薄弱学生": "从简单的3x3矩阵开始，理解二维下标"
        }
    },
    "字符数组与字符串": {
        "evaluation": "本节课整体表现良好，平均分79分。字符数组掌握较好，但字符串结束符是难点。",
        "weak_points": ["字符串结束符", "字符串输入输出"],
        "top_errors": [
            {"error_type": "字符串结束符遗漏", "percentage": 38, "cause": "对字符串存储方式理解不足"},
            {"error_type": "字符数组大小不足", "percentage": 25, "cause": "预留空间意识不足"},
            {"error_type": "字符与字符串混淆", "percentage": 20, "cause": "单引号与双引号的区别"}
        ],
        "suggestions": [
            "详细讲解字符串的存储结构",
            "强调'\\0'的作用",
            "对比字符和字符串的输入输出方式",
            "增加字符串长度计算的练习"
        ],
        "分层建议": {
            "优秀学生": "尝试实现简单的字符串处理函数",
            "中等学生": "加强字符串结束符的理解和使用",
            "薄弱学生": "区分字符和字符串，理解'\\0'的必要性"
        }
    },
    "字符串处理函数": {
        "evaluation": "本节课整体表现良好，平均分80分。字符串函数使用存在较多问题，需要加强。",
        "weak_points": ["strcpy函数", "strcmp函数", "strcat函数"],
        "top_errors": [
            {"error_type": "strcpy越界", "percentage": 35, "cause": "目标数组空间不足"},
            {"error_type": "strcmp返回值理解错误", "percentage": 30, "cause": "返回值含义不清晰"},
            {"error_type": "strcat目标空间不足", "percentage": 20, "cause": "连接前未检查空间"}
        ],
        "suggestions": [
            "强调字符串函数的安全使用",
            "讲解strcmp返回值的三种情况",
            "增加字符串函数的综合练习",
            "介绍安全的字符串操作函数"
        ],
        "分层建议": {
            "优秀学生": "尝试实现strcpy、strcmp等函数",
            "中等学生": "加强字符串函数练习，注意边界检查",
            "薄弱学生": "理解各字符串函数的功能，逐步掌握使用方法"
        }
    },
    "函数基础": {
        "evaluation": "本节课整体表现良好，平均分81分。函数定义和调用掌握较好，但返回值处理存在问题。",
        "weak_points": ["函数返回值", "函数定义"],
        "top_errors": [
            {"error_type": "return语句缺失", "percentage": 32, "cause": "对返回值要求理解不足"},
            {"error_type": "函数定义位置错误", "percentage": 25, "cause": "函数声明和定义的关系不清"},
            {"error_type": "函数声明与定义不匹配", "percentage": 20, "cause": "参数列表不一致"}
        ],
        "suggestions": [
            "强调有返回值函数必须有return语句",
            "讲解函数声明的作用",
            "增加函数定义和调用的练习",
            "介绍函数原型的概念"
        ],
        "分层建议": {
            "优秀学生": "尝试函数的递归实现",
            "中等学生": "加强return语句的使用练习",
            "薄弱学生": "从简单函数开始，理解函数定义和调用"
        }
    },
    "函数参数传递": {
        "evaluation": "本节课整体表现良好，平均分83分。是目前掌握最好的章节之一，值传递掌握较好。",
        "weak_points": ["地址传递", "数组作为参数"],
        "top_errors": [
            {"error_type": "参数类型不匹配", "percentage": 28, "cause": "参数类型要求不了解"},
            {"error_type": "取地址符遗漏", "percentage": 25, "cause": "对指针概念理解不足"},
            {"error_type": "数组作为参数时的处理错误", "percentage": 20, "cause": "数组退化为指针的特性不熟悉"}
        ],
        "suggestions": [
            "对比值传递和地址传递的差异",
            "通过swap函数实例讲解地址传递",
            "讲解数组作为函数参数的特点",
            "增加参数传递的综合练习"
        ],
        "分层建议": {
            "优秀学生": "尝试指针参数的高级用法",
            "中等学生": "加强地址传递练习",
            "薄弱学生": "理解值传递和地址传递的区别"
        }
    },
    "函数进阶": {
        "evaluation": "本节课整体表现中等，平均分76分。递归函数是主要难点，需要加强理解。",
        "weak_points": ["递归函数", "局部与全局变量"],
        "top_errors": [
            {"error_type": "递归终止条件缺失", "percentage": 40, "cause": "对递归原理理解不足"},
            {"error_type": "递归调用参数错误", "percentage": 28, "cause": "参数传递逻辑不清"},
            {"error_type": "栈溢出风险", "percentage": 20, "cause": "递归深度控制不当"}
        ],
        "suggestions": [
            "通过斐波那契数列详细讲解递归过程",
            "强调递归终止条件的重要性",
            "对比递归和迭代的优缺点",
            "讲解局部变量和全局变量的作用域"
        ],
        "分层建议": {
            "优秀学生": "分析递归算法的时间复杂度",
            "中等学生": "加强递归函数练习，注意终止条件",
            "薄弱学生": "先掌握迭代实现，再学习递归"
        }
    },
    "指针基础": {
        "evaluation": "本节课整体表现良好，平均分78分。指针概念理解存在困难，是C语言的重要难点。",
        "weak_points": ["指针运算", "指针变量"],
        "top_errors": [
            {"error_type": "指针未初始化", "percentage": 35, "cause": "指针使用前未赋值"},
            {"error_type": "野指针使用", "percentage": 28, "cause": "对指针指向的内存不了解"},
            {"error_type": "指针类型不匹配", "percentage": 22, "cause": "类型概念混淆"}
        ],
        "suggestions": [
            "通过内存示意图讲解指针概念",
            "强调指针初始化的重要性",
            "增加指针运算的练习",
            "对比指针和普通变量的区别"
        ],
        "分层建议": {
            "优秀学生": "尝试指针的高级用法",
            "中等学生": "加强指针基本操作练习",
            "薄弱学生": "理解指针的基本概念，多做简单练习"
        }
    }
}

cur.execute('SELECT * FROM report')
reports = cur.fetchall()

for report in reports:
    lesson_id = report['lesson_id']
    
    cur.execute('SELECT title FROM lesson WHERE id = ?', (lesson_id,))
    lesson = cur.fetchone()
    if not lesson:
        continue
    
    title = lesson['title']
    
    template = suggestion_templates.get(title)
    if not template:
        print(f"未找到课时 '{title}' 的建议模板")
        continue
    
    ai_suggest_json = json.dumps(template, ensure_ascii=False)
    
    cur.execute('UPDATE report SET ai_suggest = ? WHERE lesson_id = ?', (ai_suggest_json, lesson_id))
    
    print(f"已更新课时 '{title}' 的AI建议")

conn.commit()
conn.close()

print("\n所有报告已更新完成！")