"""
课程路由
"""
from fastapi import APIRouter
from database import get_conn

router = APIRouter(prefix="/api/course", tags=["课程"])


@router.get("/list")
def list_courses(token: str = ""):
    from router.user import verify_token
    user = verify_token(token)
    if not user:
        return {"code": 401, "msg": "未登录", "data": []}

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM course WHERE teacher_id = ? ORDER BY id",
        (user["id"],)
    )
    rows = cur.fetchall()
    conn.close()
    return {"code": 200, "data": [dict(r) for r in rows]}


@router.post("/create")
def create_course(token: str = "", course_name: str = ""):
    from router.user import verify_token
    user = verify_token(token)
    if not user:
        return {"code": 401, "msg": "未登录"}

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO course (course_name, teacher_id) VALUES (?, ?)",
        (course_name, user["id"])
    )
    course_id = cur.lastrowid
    conn.commit()
    conn.close()
    return {"code": 200, "msg": "创建成功", "data": {"id": course_id}}
