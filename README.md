# C语言教学效果AI评估系统

**本地化学情分析工具 · Vue3 + FastAPI + SQLite**

让每一节课都有数据支撑 — 上课 → 练习 → 评估 → 改进

---

## 🚀 快速启动

### 方法一：一键启动（推荐）

双击运行项目根目录的 **`启动系统.bat`**，自动启动前后端服务。

### 方法二：手动启动

```bash
# 1. 启动后端（端口 8765）
cd C语言教学评估系统/backend
python main.py

# 2. 新开一个终端，启动前端（端口 5173）
cd C语言教学评估系统/frontend
npm install
npm run dev
```

然后访问 **http://localhost:5173**

---

## 👤 测试账号

| 用户名 | 密码 | 姓名 |
|--------|------|------|
| admin  | 123456 | 张老师 |

---

## 📋 完整功能流程

```
教师登录
    ↓
新建课时 → 配置知识点 + 课堂题目 → 生成学生提交入口
    ↓
学生扫码/点链接 → 填写学号 → 粘贴C语言代码 → 提交
    ↓
教师触发AI批量评估
    ↓
查看 Dashboard 评估总览（掌握率/知识点/错误分布/等级）
    ↓
查看详细报告 → 导出PDF报告
```

---

## 📁 项目结构

```
C语言教学评估系统/
│
├── backend/                        # FastAPI 后端
│   ├── main.py                     # 服务入口（uvicorn）
│   ├── database.py                 # SQLite 初始化 + CRUD
│   ├── ai_evaluator.py            # AI 评估核心逻辑
│   ├── router/                     # API 路由
│   │   ├── user.py                # 登录/登出
│   │   ├── course.py              # 课程管理
│   │   ├── lesson.py             # 课时管理
│   │   ├── submit.py             # 学生提交
│   │   └── report.py             # 评估报告 + PDF导出
│   ├── c_eval.db                  # SQLite 数据库文件（自动生成）
│   └── requirements.txt
│
├── frontend/                       # Vue3 前端
│   ├── src/
│   │   ├── views/                 # 6个页面
│   │   │   ├── Login.vue          # 登录页
│   │   │   ├── Home.vue           # 课时列表
│   │   │   ├── LessonConfig.vue   # 课时配置
│   │   │   ├── Submit.vue         # 学生提交
│   │   │   ├── Dashboard.vue      # 评估总览
│   │   │   └── ReportDetail.vue   # 详细报告
│   │   ├── api/                   # API 接口封装
│   │   └── router/               # Vue Router 路由
│   └── package.json
│
├── 启动系统.bat                    # 一键启动脚本
└── README.md
```

---

## 🤖 AI 评估配置（可选）

系统内置**模拟评估器**，无需配置 AI 也能正常使用。

启用真实 AI 评估：

```bash
# Windows：设置环境变量后重启后端
set ZHIPU_API_KEY=你的智谱AI密钥
```

或在 `backend/ai_evaluator.py` 中直接修改：
```python
ZHIPU_API_KEY = "你的智谱AI密钥"
```

**智谱AI申请**：https://open.bigmodel.cn/ （新用户有大量免费额度）

---

## 📊 数据库表结构

| 表名 | 说明 |
|------|------|
| admin | 教师账号 |
| course | 课程 |
| lesson | 课时（知识点+题目+状态） |
| submit | 学生提交（代码+AI评估结果） |
| report | 评估汇总报告 |

---

## 🔧 技术栈

| 层级 | 技术 |
|------|------|
| 前端框架 | Vue3 + Vite |
| UI 组件 | Element Plus |
| 图表 | ECharts |
| HTTP | Axios |
| 后端框架 | FastAPI |
| 数据库 | SQLite（本地文件） |
| AI 模型 | 智谱 GLM-4-Flash（可选） |
| PDF 生成 | ReportLab |

---

## 📌 注意事项

1. **学生无需登录**，直接通过链接/二维码提交代码，相同学号可覆盖
2. 数据库为本地文件 `backend/c_eval.db`，备份该文件即可备份数据
3. 前端开发服务器默认端口 **5173**，后端 API 端口 **8765**
4. 修改后端代码后自动重载（uvicorn --reload）
