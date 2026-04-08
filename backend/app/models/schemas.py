"""
Pydantic 数据模型 — 请求/响应 Schema
"""
from typing import Optional
from pydantic import BaseModel


# ===== 词库相关 =====

class WordSentence(BaseModel):
    en: str
    zh: str


class WordDetail(BaseModel):
    word: str
    phonetic: str
    meaning: str
    part_of_speech: str = ""
    category: str = ""
    grade: int = 4
    difficulty: int = 1
    sentences: list[WordSentence] = []
    pronunciation_tips: str = ""
    common_mistakes: list[str] = []


class WordSearchResponse(BaseModel):
    total: int
    words: list[WordDetail]


# ===== 对话相关 =====

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatMessage(BaseModel):
    role: str
    content: str
    created_at: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    session_id: str
    messages: list[ChatMessage] = []
    speak_text: Optional[str] = None  # 点喇叭要朗读的英语内容（仅单词本身）


class ChatSession(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str
    message_count: int = 0


# ===== 发音相关 =====

class TTSRequest(BaseModel):
    text: str
    speed: float = 1.0


class PronunciationResult(BaseModel):
    score: int
    accuracy: float
    fluency: float
    completeness: float
    recognized_text: str
    target_text: str
    feedback: str
    tips: list[str] = []


# ===== OCR 相关 =====

class OCRResult(BaseModel):
    recognized_text: str
    words: list[WordDetail] = []
    sentences: list[str] = []


# ===== 单词本相关 =====

class WordBookItem(BaseModel):
    id: int
    word: str
    phonetic: Optional[str] = None
    meaning: Optional[str] = None
    grade: Optional[int] = None
    category: Optional[str] = None
    mastery_level: int = 0
    review_count: int = 0
    added_at: str
    last_reviewed: Optional[str] = None


class AddWordRequest(BaseModel):
    word: str
    phonetic: Optional[str] = None
    meaning: Optional[str] = None
    grade: Optional[int] = None
    category: Optional[str] = None
