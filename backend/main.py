"""
C语言教学效果AI评估系统 - FastAPI 后端
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from database import init_db
from router import user, course, lesson, submit, report, settings

# 初始化数据库
init_db()

app = FastAPI(
    title="C语言教学效果AI评估系统",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 全局异常
@app.exception_handler(Exception)
async def global_exception(request: Request, exc: Exception):
    return JSONResponse({"code": 500, "msg": str(exc), "data": None})


# 注册路由
app.include_router(user.router)
app.include_router(course.router)
app.include_router(lesson.router)
app.include_router(submit.router)
app.include_router(report.router)
app.include_router(settings.router)


@app.get("/")
def root():
    return {"msg": "C语言教学效果AI评估系统 API", "version": "1.0.0", "docs": "/docs"}


@app.get("/api/health")
def health():
    return {"code": 200, "msg": "OK"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8765, reload=True)
