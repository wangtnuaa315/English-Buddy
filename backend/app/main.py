"""
English Buddy — 小学英语助教 Agent
FastAPI 应用入口
"""
import sys
import io
from contextlib import asynccontextmanager

# 修复 Windows 终端 GBK 编码问题
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import HOST, PORT, DEBUG, TTS_CACHE_DIR, AUDIO_CACHE_DIR
from app.models.database import init_db
from app.routers import dictionary, chat, pronunciation, ocr, wordbook


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动/关闭时执行的操作"""
    # 启动：初始化数据库
    await init_db()
    print("[OK] Database initialized")
    print("[OK] English Buddy API started!")
    yield
    # 关闭
    print("[OK] English Buddy API stopped")


app = FastAPI(
    title="English Buddy API",
    description="小学英语助教 Agent 后端服务",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS 中间件 — 允许前端 H5 跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发阶段允许所有来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件 — TTS 音频缓存
app.mount("/audio/tts", StaticFiles(directory=str(TTS_CACHE_DIR)), name="tts_cache")
app.mount("/audio/records", StaticFiles(directory=str(AUDIO_CACHE_DIR)), name="audio_cache")

# 注册路由
app.include_router(dictionary.router, prefix="/api/dictionary", tags=["词库"])
app.include_router(chat.router, prefix="/api/chat", tags=["AI对话"])
app.include_router(pronunciation.router, prefix="/api/pronunciation", tags=["发音"])
app.include_router(ocr.router, prefix="/api/ocr", tags=["OCR识别"])
app.include_router(wordbook.router, prefix="/api/wordbook", tags=["单词本"])


@app.get("/api/health")
async def health_check():
    """健康检查接口"""
    return {"status": "ok", "service": "English Buddy API"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=DEBUG)
