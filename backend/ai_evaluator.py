"""
AI 代码评估模块（对接通义千问 qwen-turbo）
"""
import json
import os
import requests

# 通义千问 API 地址
API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"

# 默认模型和 API Key
DEFAULT_MODEL = "qwen-turbo"
API_KEY = ""


def _get_db_setting(key: str, default: str = "") -> str:
    """从数据库读取单个配置项"""
    try:
        import database
        conn = database.get_conn()
        cur = conn.cursor()
        cur.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cur.fetchone()
        conn.close()
        if row:
            return row[0] or ""
    except Exception:
        pass
    return default


def is_qwen_enabled() -> bool:
    """检查是否启用通义千问 AI（默认启用）"""
    val = _get_db_setting("qwen_enabled")
    return val != "false"


def get_model_name() -> str:
    """获取当前选中的模型名称"""
    return _get_db_setting("model_name", DEFAULT_MODEL)


def get_api_key() -> str:
    """获取 API Key（优先数据库配置）"""
    key = _get_db_setting("qwen_api_key")
    return key if key else API_KEY


# ============================================================
# 预定义错误类型库（通用 + 专项）
# ============================================================
ERROR_TYPE_LIBRARY = {
    # 通用型
    "语法错误": "代码不符合C语言语法规范，如括号不匹配、缺少分号等",
    "变量未定义": "使用了未声明或未定义的变量",
    "变量未初始化": "变量声明后未赋初值就使用",
    "格式不规范": "代码缩进混乱、命名不规范、注释缺失等",

    # 循环专项
    "循环边界错误": "循环条件边界设置不当，如 i<=n 写成 i<n",
    "死循环": "循环条件永远为真，导致程序无法结束",
    "循环变量未更新": "循环变量在循环体内未改变，可能导致死循环",
    "循环体花括号缺失": "if/for/while后只有一条语句但缺少花括号",

    # 数组专项
    "数组下标越界": "访问数组时下标超出有效范围",
    "数组未初始化": "数组未进行初始化，元素值为随机数",
    "数组大小不匹配": "数组定义大小与实际使用不匹配",

    # 指针专项
    "野指针使用": "使用了未指向有效内存的指针",
    "空指针解引用": "对空指针(NULL)进行解引用操作",
    "指针类型不匹配": "指针类型与所指向的数据类型不匹配",
    "取地址符遗漏": "scanf或需要地址的地方遗漏了&符号",

    # 函数专项
    "return语句缺失": "有返回值的函数缺少return语句",
    "参数类型不匹配": "函数调用时参数类型或数量不匹配",
    "递归终止条件错误": "递归函数终止条件设置错误",

    # 逻辑专项
    "比较运算符错误": "使用了错误的比较运算符，如==写成=",
    "条件判断错误": "if/while条件表达式逻辑错误",
    "条件分支遗漏": "应该判断的情况未做判断",
    "逻辑运算符使用错误": "||和&&混淆，或逻辑表达式错误",

    # 输入输出专项
    "scanf取地址符遗漏": "scanf中变量前缺少取地址符&",
    "格式控制符不匹配": "printf/scanf格式符与变量类型不匹配",
    "输入数据范围错误": "未考虑输入数据的边界情况",

    # 字符串专项
    "字符串结束符遗漏": "字符数组未以'\0'结尾",
    "字符串越界": "字符串操作超出数组长度",
    "字符串函数误用": "strcpy/strcat等函数参数使用错误",

    # 结构体专项
    "结构体成员访问错误": "结构体成员访问符号错误，应使用.或->",
    "结构体定义错误": "结构体定义语法或成员列表错误",
}

# 错误类型描述（用于提示AI理解每个类型）
ERROR_TYPE_DESCRIPTIONS = "\n".join([f"- {k}: {v}" for k, v in ERROR_TYPE_LIBRARY.items()])


# ============================================================
# 学生代码评估提示词
# ============================================================
SYSTEM_PROMPT_STUDENT = f"""你是专业的C语言课堂教学效果评估师，只根据本节课知识点评估学生代码。
必须严格返回JSON，禁止多余文字、解释、备注。

【错误类型库】（必须从以下类型中选择1-3种，选择最相关的）
{ERROR_TYPE_DESCRIPTIONS}

【评分标准】（严格执行）
- 代码完全正确，能正常运行：90-100分
- 有1个轻微问题（格式不规范等不影响运行的）：78-85分
- 有1个问题：78-85分
- 有2个问题：70-78分
- 有3个问题：60-70分
- 有4个以上问题：30-60分
- 代码基本正确但运行出错：20-40分
- 代码完全错误：0-20分

【评估输出规则】
1. 必须返回固定 JSON 格式，不允许自由发挥
2. error_types：从错误类型库中选择 1-3 种，以数组返回
3. 同一根源导致的多个错误，只算 1 种错误类型
4. 有因果关系的错误，只算 1 种错误类型
5. error_details 每项必须包含：
   - line_no：行号
   - error_desc：错误描述（从库中复制）
   - fix_suggestion：具体可执行修改建议
6. analysis：分析代码功能、错误位置、扣分原因
7. suggestion：给出可落地的改进方向
8. 代码完全正确时：error_types = []，error_details = []

返回JSON格式：
{{
  "score": 0-100,
  "mastered_points": ["已掌握的知识点"],
  "unmastered_points": ["未掌握的知识点"],
  "error_types": ["错误类型1", "错误类型2"],
  "analysis": "具体分析",
  "suggestion": "可操作的改进建议",
  "error_details": [
    {{"line_no": 行号, "error_desc": "错误类型", "fix_suggestion": "修改建议"}}
  ]
}}"""


# ============================================================
# 教师教学建议提示词
# ============================================================
SYSTEM_PROMPT_TEACHER = """
你是一个JSON格式输出器。你的唯一任务是输出符合JSON规范的字符串。

【指令】
根据提供的班级评估数据，生成结构化的教学建议JSON。

【JSON输出结构】
{
  "evaluation": "字符串，2-3句话概括班级整体表现，必须包含平均分",
  "weak_points": ["知识点1", "知识点2"],
  "top_errors": [
    {"error_type": "错误类型名称", "percentage": 整数, "cause": "错误原因分析"},
    {"error_type": "错误类型名称", "percentage": 整数, "cause": "错误原因分析"},
    {"error_type": "错误类型名称", "percentage": 整数, "cause": "错误原因分析"}
  ],
  "suggestions": ["教学建议1", "教学建议2", "教学建议3", "教学建议4"],
  "分层建议": {
    "优秀学生": "针对优秀学生的具体建议",
    "中等学生": "针对中等学生的具体建议",
    "薄弱学生": "针对薄弱学生的具体建议"
  }
}

【强制规则】
1. 只输出JSON，不输出任何其他文字
2. 不要包含任何解释、说明、备注
3. 不要用```json或任何markdown包裹
4. 确保JSON格式正确，所有字符串用双引号，逗号正确
5. top_errors数组必须有3个元素
6. suggestions数组必须有4个元素
7. 分层建议必须包含三个键：优秀学生、中等学生、薄弱学生
"""


def evaluate_code(code: str, points: list, task: str) -> dict:
    """调用通义千问 AI 评估学生代码"""
    user_prompt = f"""【课题题目】
{task}

【本节课知识点】
{', '.join(points)}

【学生提交代码】
```{code}
```

请严格按照JSON格式评估。"""

    try:
        payload = {
            "model": get_model_name(),
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT_STUDENT},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.1,
            "max_tokens": 512
        }
        body = json.dumps(payload, ensure_ascii=False)

        headers = {
            "Authorization": f"Bearer {get_api_key()}",
            "Content-Type": "application/json"
        }

        resp = requests.post(API_URL, headers=headers, data=body.encode('utf-8'), timeout=60)
        resp.raise_for_status()
        data = resp.json()

        result_text = data["choices"][0]["message"]["content"].strip()

        # 提取 JSON（可能包裹在 ```json 中）
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0]
        elif "```" in result_text:
            result_text = result_text.split("```")[1].split("```")[0]

        result = json.loads(result_text.strip())

        # 强制修正分数，确保符合评分标准
        error_count = len(result.get("error_types", []))
        original_score = result.get("score", 0)

        # 根据错误数量修正分数
        if error_count == 0:
            corrected_score = max(original_score, 90)
        elif error_count == 1:
            corrected_score = max(original_score, 78)
        elif error_count == 2:
            corrected_score = max(original_score, 70)
        elif error_count == 3:
            corrected_score = max(original_score, 60)
        else:
            corrected_score = max(original_score, 30)

        result["score"] = corrected_score

        # 兼容旧字段
        if "is_correct" not in result:
            result["is_correct"] = result.get("score", 0) >= 60

        return result

    except requests.exceptions.Timeout:
        raise Exception("AI服务请求超时，请重试")
    except requests.exceptions.HTTPError as e:
        err_text = ""
        try:
            err_data = e.response.json()
            err_text = err_data.get("error", {}).get("message", str(e))
        except Exception:
            err_text = e.response.text[:200]
        raise Exception(f"AI服务错误({e.response.status_code}): {err_text}")
    except Exception as e:
        raise Exception(f"AI评估出错: {str(e)}")


def generate_teaching_suggestion(
    lesson_title: str,
    points: list,
    task: str,
    submit_count: int,
    avg_score: float,
    score_distribution: dict,
    point_stats: dict,
    error_stats: dict
) -> dict:
    """调用通义千问 AI 生成教学建议"""
    user_prompt = f"""【课时信息】
课程名称：C语言程序设计
本节课题：{lesson_title}
本节知识点：{', '.join(points)}
本节任务：{task}

【班级评估数据】
- 提交人数：{submit_count}人
- 平均分：{avg_score:.1f}分
- 分数分布：
  - 优秀(≥90)：{score_distribution.get("优秀", 0)}人
  - 良好(80-89)：{score_distribution.get("良好", 0)}人
  - 合格(60-79)：{score_distribution.get("合格", 0)}人
  - 待提升(<60)：{score_distribution.get("待提升", 0)}人

【知识点掌握率】
{json.dumps(point_stats, ensure_ascii=False, indent=2)}

【错误类型统计】（前5种高频错误）
{json.dumps(dict(list(error_stats.items())[:5]), ensure_ascii=False, indent=2)}

请严格按照JSON格式生成教学建议。"""

    try:
        payload = {
            "model": get_model_name(),
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT_TEACHER},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.3,
            "max_tokens": 1024
        }
        body = json.dumps(payload, ensure_ascii=False)

        headers = {
            "Authorization": f"Bearer {get_api_key()}",
            "Content-Type": "application/json"
        }

        resp = requests.post(API_URL, headers=headers, data=body.encode('utf-8'), timeout=60)
        resp.raise_for_status()
        data = resp.json()

        result_text = data["choices"][0]["message"]["content"].strip()

        # 提取 JSON
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0]
        elif "```" in result_text:
            result_text = result_text.split("```")[1].split("```")[0]

        result = json.loads(result_text.strip())
        return result

    except requests.exceptions.Timeout:
        raise Exception("AI教学建议生成超时，请重试")
    except requests.exceptions.HTTPError as e:
        err_text = ""
        try:
            err_data = e.response.json()
            err_text = err_data.get("error", {}).get("message", str(e))
        except Exception:
            err_text = e.response.text[:200]
        raise Exception(f"AI服务错误({e.response.status_code}): {err_text}")
    except Exception as e:
        raise Exception(f"教学建议生成出错: {str(e)}")
