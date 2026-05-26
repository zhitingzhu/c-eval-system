"""
学生提交路由（无需登录）
"""
import json
from fastapi import APIRouter
from pydantic import BaseModel
from database import get_conn
from ai_evaluator import evaluate_code

router = APIRouter(prefix="/api/submit", tags=["提交"])


class SubmitCodeReq(BaseModel):
    lesson_id: int
    student_id: str
    code: str


@router.get("/info")
def get_submit_info(token: str = ""):
    """获取提交页信息（课题+题目），学生无需token"""
    conn = get_conn()
    cur = conn.cursor()

    # 尝试用 token 查（lesson_id 加密形式）
    cur.execute("SELECT * FROM lesson WHERE id = ?", (int(token) if token.isdigit() else 0,))
    r = cur.fetchone()
    if not r:
        # token 格式: lsxxxxxxxx
        cur.execute("""
            SELECT l.* FROM lesson l
            WHERE l.id = (SELECT lesson_id FROM (
                SELECT lesson_id, ROW_NUMBER() OVER(ORDER BY id) as rn FROM lesson WHERE status > 0
            ) WHERE rn = ?)
        """, (int(token.replace("ls", "")) % 1000 + 1,))
        r = cur.fetchone()

    conn.close()
    if not r:
        return {"code": 404, "msg": "提交入口不存在或已关闭"}

    d = dict(r)
    d["points"] = json.loads(d["points"]) if isinstance(d["points"], str) else d["points"]
    d["code"] = ""   # 不暴露参考代码
    return {"code": 200, "data": d}


@router.get("/info2")
def get_submit_info2(lesson_id: int = 0):
    """直接用 lesson_id 获取提交页信息"""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM lesson WHERE id = ? AND status > 0", (lesson_id,))
    r = cur.fetchone()
    conn.close()

    if not r:
        return {"code": 404, "msg": "课时不存在或未开放提交"}

    d = dict(r)
    d["points"] = json.loads(d["points"]) if isinstance(d["points"], str) else d["points"]
    return {"code": 200, "data": d}


@router.post("/code")
def submit_code(req: SubmitCodeReq):
    """学生提交代码（无需登录）"""
    conn = get_conn()
    cur = conn.cursor()

    # 检查课时是否存在
    cur.execute("SELECT * FROM lesson WHERE id = ? AND status > 0", (req.lesson_id,))
    lesson = cur.fetchone()
    if not lesson:
        conn.close()
        return {"code": 404, "msg": "课时不存在或提交已关闭"}

    # 获取知识点和题目
    points = json.loads(lesson["points"]) if isinstance(lesson["points"], str) else lesson["points"]
    task = lesson["task"]

    # 相同学号覆盖提交
    cur.execute(
        "SELECT id FROM submit WHERE lesson_id=? AND student_id=?",
        (req.lesson_id, req.student_id)
    )
    existing = cur.fetchone()

    # 立即 AI 评估（同步）
    ai_result = evaluate_code(req.code, points, task)
    ai_json = json.dumps(ai_result, ensure_ascii=False)

    if existing:
        cur.execute("""
            UPDATE submit SET code=?, ai_result=?, score=?, created_at=CURRENT_TIMESTAMP
            WHERE id=?
        """, (req.code, ai_json, ai_result.get("score", 0), existing["id"]))
    else:
        cur.execute("""
            INSERT INTO submit (lesson_id, student_id, code, ai_result, score)
            VALUES (?, ?, ?, ?, ?)
        """, (req.lesson_id, req.student_id, req.code, ai_json, ai_result.get("score", 0)))

    conn.commit()
    conn.close()
    return {"code": 200, "msg": "提交成功", "data": ai_result}


@router.get("/list")
def get_submits(token: str = "", lesson_id: int = 0):
    """获取某课时的所有提交列表"""
    from router.user import verify_token
    user = verify_token(token)
    if not user:
        return {"code": 401, "msg": "未登录", "data": []}

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, student_id, score, created_at FROM submit WHERE lesson_id=? ORDER BY id",
        (lesson_id,)
    )
    rows = cur.fetchall()
    conn.close()
    return {"code": 200, "data": [dict(r) for r in rows]}
