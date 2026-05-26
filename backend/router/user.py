"""
用户认证路由
"""
import hashlib
import secrets
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel
from database import get_conn

router = APIRouter(prefix="/api/user", tags=["用户"])

# 简单内存 Token 存储（生产环境请用 Redis）
TOKEN_STORE = {}


class LoginReq(BaseModel):
    username: str
    password: str


@router.post("/login")
def login(req: LoginReq):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM admin WHERE username = ?", (req.username,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return {"code": 401, "msg": "用户名或密码错误", "data": None}

    pwd_md5 = hashlib.md5(req.password.encode()).hexdigest()
    if row["password"] != pwd_md5:
        return {"code": 401, "msg": "用户名或密码错误", "data": None}

    # 生成 Token
    token = secrets.token_hex(16)
    TOKEN_STORE[token] = {"id": row["id"], "name": row["name"], "username": row["username"]}

    return {
        "code": 200,
        "msg": "登录成功",
        "data": {
            "token": token,
            "user": {"id": row["id"], "name": row["name"], "username": row["username"]}
        }
    }


@router.post("/logout")
def logout(token: str = ""):
    if token in TOKEN_STORE:
        del TOKEN_STORE[token]
    return {"code": 200, "msg": "已退出"}


@router.get("/me")
def get_me(token: str = ""):
    if token not in TOKEN_STORE:
        raise HTTPException(status_code=401, detail="未登录")
    return {"code": 200, "data": TOKEN_STORE[token]}


def verify_token(token: str) -> dict | None:
    return TOKEN_STORE.get(token)
