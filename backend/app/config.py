import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# API 配置
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
DASHSCOPE_BASE_URL = os.getenv(
    "DASHSCOPE_BASE_URL",
    "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
)
DASHSCOPE_TIMEOUT = float(os.getenv("DASHSCOPE_TIMEOUT", "60"))
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
DEBUG = os.getenv("DEBUG", "true").lower() == "true"

# 通义千问模型配置
QWEN_CHAT_MODEL = os.getenv("QWEN_CHAT_MODEL", "qwen3.5-flash")     # 日常对话，低延迟高性价比
QWEN_VL_MODEL = os.getenv("QWEN_VL_MODEL", "qwen3.5-plus")          # 图片识别，兼顾 OCR 效果与成本
QWEN_AUDIO_MODEL = os.getenv("QWEN_AUDIO_MODEL", "qwen-omni-turbo")      # 音频理解

# TTS 配置
TTS_VOICE = os.getenv("TTS_VOICE", "en-US-AvaMultilingualNeural")
TTS_CACHE_DIR = BASE_DIR / "cache" / "tts"
TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)

# 数据库
DATABASE_PATH = BASE_DIR / "data" / "english_buddy.db"
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

# 词库目录
DICTIONARY_DIR = BASE_DIR / "data" / "dictionary"
DICTIONARY_DIR.mkdir(parents=True, exist_ok=True)

# 录音缓存
AUDIO_CACHE_DIR = BASE_DIR / "cache" / "audio"
AUDIO_CACHE_DIR.mkdir(parents=True, exist_ok=True)
