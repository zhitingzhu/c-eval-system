"""
课时路由
"""
import json
import uuid
from fastapi import APIRouter
from database import get_conn

router = APIRouter(prefix="/api/lesson", tags=["课时"])


@router.get("/list")
def list_lessons(token: str = "", course_id: int = 0):
    from router.user import verify_token
    user = verify_token(token)
    if not user:
        return {"code": 401, "msg": "未登录", "data": []}

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """SELECT l.*, (SELECT COUNT(*) FROM submit WHERE lesson_id = l.id) as submit_num 
           FROM lesson l WHERE l.course_id = ? ORDER BY l.class_time, l.id""",
        (course_id,)
    )
    rows = cur.fetchall()
    conn.close()

    result = []
    for r in rows:
        d = dict(r)
        if isinstance(d.get("points"), str):
            d["points"] = json.loads(d["points"])
        d["status_text"] = ["未开始评估", "评估中", "已完成"][d.get("status", 0)]
        result.append(d)
    return {"code": 200, "data": result}


@router.post("/save")
def save_lesson(token: str = "",
                lesson_id: int = 0,
                course_id: int = 0,
                title: str = "",
                points: str = "",
                task: str = "",
                total_students: int = 0):
    """保存或新建课时"""
    from router.user import verify_token
    user = verify_token(token)
    if not user:
        return {"code": 401, "msg": "未登录"}

    # 解析 points
    if isinstance(points, str):
        try:
            points = json.loads(points)
        except:
            points = [p.strip() for p in points.split(",") if p.strip()]

    conn = get_conn()
    cur = conn.cursor()

    if lesson_id > 0:
        # 更新已有课时
        cur.execute("""
            UPDATE lesson SET title=?, points=?, task=?, total_students=?, status=1
            WHERE id=? AND course_id=?
        """, (title, json.dumps(points, ensure_ascii=False), task, total_students, lesson_id, course_id))
        conn.commit()
        conn.close()
        return {"code": 200, "msg": "更新成功", "data": {"id": lesson_id}}

    # 新建课时
    cur.execute("""
        INSERT INTO lesson (course_id, title, points, task, status, total_students)
        VALUES (?, ?, ?, ?, 1, ?)
    """, (course_id, title, json.dumps(points, ensure_ascii=False), task, total_students))
    new_id = cur.lastrowid
    conn.commit()
    conn.close()
    return {"code": 200, "msg": "创建成功", "data": {"id": new_id}}


@router.get("/detail")
def get_lesson(token: str = "", lesson_id: int = 0):
    """获取课时详情"""
    from router.user import verify_token
    user = verify_token(token)
    if not user:
        return {"code": 401, "msg": "未登录"}

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM lesson WHERE id = ?", (lesson_id,))
    r = cur.fetchone()
    conn.close()

    if not r:
        return {"code": 404, "msg": "课时不存在"}

    d = dict(r)
    d["points"] = json.loads(d["points"]) if isinstance(d["points"], str) else d["points"]
    d["status_text"] = ["未开始评估", "评估中", "已完成"][d.get("status", 0)]
    return {"code": 200, "data": d}


@router.get("/submit_token")
def get_submit_token(token: str = "", lesson_id: int = 0):
    """生成学生提交入口 Token"""
    from router.user import verify_token
    user = verify_token(token)
    if not user:
        return {"code": 401, "msg": "未登录"}

    # 生成唯一 Token（简化版：直接用 lesson_id 作为标识）
    submit_token = f"ls{uuid.uuid4().hex[:8]}"
    return {"code": 200, "data": {"token": submit_token, "lesson_id": lesson_id}}


@router.post("/delete")
def delete_lesson(token: str = "", lesson_id: int = 0):
    """删除课时及其关联数据"""
    from router.user import verify_token
    user = verify_token(token)
    if not user:
        return {"code": 401, "msg": "未登录"}

    conn = get_conn()
    cur = conn.cursor()
    
    # 检查课时是否存在
    cur.execute("SELECT id FROM lesson WHERE id = ?", (lesson_id,))
    if not cur.fetchone():
        conn.close()
        return {"code": 404, "msg": "课时不存在"}
    
    # 删除关联的提交记录
    cur.execute("DELETE FROM submit WHERE lesson_id = ?", (lesson_id,))
    # 删除关联的报告
    cur.execute("DELETE FROM report WHERE lesson_id = ?", (lesson_id,))
    # 删除课时
    cur.execute("DELETE FROM lesson WHERE id = ?", (lesson_id,))
    
    conn.commit()
    conn.close()
    
    return {"code": 200, "msg": "删除成功"}
