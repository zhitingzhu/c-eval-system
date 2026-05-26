"""
系统设置 API 路由
"""
from fastapi import APIRouter, Query
import database
import requests
import json

router = APIRouter(prefix="/api/settings", tags=["settings"])

# 通义千问 API 地址
API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
DEFAULT_MODEL = "qwen-turbo"
DEFAULT_API_KEY = ""


@router.get("/get")
async def get_settings():
    """获取所有配置"""
    conn = database.get_conn()
    cur = conn.cursor()
    cur.execute("SELECT key, value FROM settings")
    rows = cur.fetchall()
    conn.close()

    settings = {}
    for row in rows:
        settings[row["key"]] = row["value"]

    # 默认启用通义千问
    return {
        "code": 200,
        "data": {
            "qwen_api_key": settings.get("qwen_api_key", DEFAULT_API_KEY),
            "qwen_enabled": settings.get("qwen_enabled", "true"),
            "model_name": settings.get("model_name", DEFAULT_MODEL),
        }
    }


@router.post("/save")
async def save_settings(key: str = Query(...), value: str = Query(...)):
    """保存配置项"""
    conn = database.get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO settings (key, value, updated_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(key) DO UPDATE SET value = ?, updated_at = CURRENT_TIMESTAMP
    """, (key, value, value))
    conn.commit()
    conn.close()
    return {"code": 200, "msg": "保存成功"}


@router.post("/test")
async def test_qwen_key(api_key: str = Query(...)):
    """测试通义千问 API Key 是否有效"""
    try:
        payload = {
            "model": DEFAULT_MODEL,
            "messages": [{"role": "user", "content": "你好"}],
            "max_tokens": 20
        }
        body = json.dumps(payload, ensure_ascii=False)
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        resp = requests.post(API_URL, headers=headers, data=body.encode('utf-8'), timeout=30)

        if resp.status_code == 200:
            return {"code": 200, "msg": "API Key 有效 ✓", "data": {"ok": True}}
        else:
            err_text = resp.text[:200]
            try:
                err_data = resp.json()
                err_text = err_data.get("error", {}).get("message", err_text)
            except Exception:
                pass
            return {"code": 400, "msg": f"API 返回错误({resp.status_code}): {err_text}", "data": {"ok": False}}
    except Exception as e:
        return {"code": 400, "msg": f"测试失败: {str(e)}", "data": {"ok": False}}
