import re
import traceback
import uuid

from fastapi import APIRouter, HTTPException

from app.models.database import get_db
from app.models.schemas import ChatRequest, ChatResponse, ChatMessage, ChatSession
from app.services.qwen_service import qwen_service
from app.prompts.tutor import TUTOR_SYSTEM_PROMPT

router = APIRouter()


def extract_english_word(message: str) -> str | None:
    """
    从用户的提问中提取需要朗读的英语内容。
    例如："classroom 怎么读？" → "classroom"
         "apple 是什么意思" → "apple"
         "教我动物的英语" → None（没有明确单词，不触发 TTS）
    """
    # 优先匹配消息里出现的完整英语单词/短语（排除中文、标点）
    matches = re.findall(r'[a-zA-Z][a-zA-Z\-\']*(?:\s+[a-zA-Z][a-zA-Z\-\']*)*', message)
    if matches:
        # 取最长的英语片段（通常就是用户想问的单词或短语）
        return max(matches, key=len)
    return None


@router.post("/send", response_model=ChatResponse)
async def send_message(request: ChatRequest):
    """
    发送消息并获取 AI 回复
    
    - 如果没有 session_id，自动创建新会话
    - 自动加载历史消息保持上下文
    - 对话记录自动保存到数据库
    """
    db = await get_db()

    try:
        session_id = request.session_id

        # 如果没有 session_id，创建新会话
        if not session_id:
            session_id = str(uuid.uuid4())
            await db.execute(
                "INSERT INTO chat_sessions (id, title) VALUES (?, ?)",
                (session_id, request.message[:20] + "..."),
            )
            await db.commit()

        # 保存用户消息
        await db.execute(
            "INSERT INTO chat_messages (session_id, role, content) VALUES (?, ?, ?)",
            (session_id, "user", request.message),
        )
        await db.commit()

        # 加载历史消息（最近 20 条）
        cursor = await db.execute(
            """SELECT role, content FROM chat_messages 
               WHERE session_id = ? 
               ORDER BY created_at DESC LIMIT 20""",
            (session_id,),
        )
        rows = await cursor.fetchall()
        
        # 构建消息列表（系统提示 + 历史消息）
        messages = [{"role": "system", "content": TUTOR_SYSTEM_PROMPT}]
        
        # 历史消息按时间正序排列
        for row in reversed(rows):
            messages.append({"role": row[0], "content": row[1]})

        # 调用通义千问
        reply = await qwen_service.chat(messages)

        # 保存 AI 回复
        await db.execute(
            "INSERT INTO chat_messages (session_id, role, content) VALUES (?, ?, ?)",
            (session_id, "assistant", reply),
        )

        # 更新会话时间
        await db.execute(
            "UPDATE chat_sessions SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (session_id,),
        )
        await db.commit()

        return ChatResponse(
            reply=reply,
            session_id=session_id,
            speak_text=extract_english_word(request.message),
        )
    except Exception as exc:
        print(f"Chat API exception: {exc}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(exc))

    finally:
        await db.close()


@router.get("/sessions", response_model=list[ChatSession])
async def get_sessions():
    """获取所有对话会话列表"""
    db = await get_db()
    try:
        cursor = await db.execute(
            """SELECT s.id, s.title, s.created_at, s.updated_at,
                      COUNT(m.id) as message_count
               FROM chat_sessions s
               LEFT JOIN chat_messages m ON s.id = m.session_id
               GROUP BY s.id
               ORDER BY s.updated_at DESC"""
        )
        rows = await cursor.fetchall()
        return [
            ChatSession(
                id=row[0],
                title=row[1],
                created_at=row[2],
                updated_at=row[3],
                message_count=row[4],
            )
            for row in rows
        ]
    finally:
        await db.close()


@router.get("/sessions/{session_id}/messages", response_model=list[ChatMessage])
async def get_session_messages(session_id: str):
    """获取指定会话的所有消息"""
    db = await get_db()
    try:
        cursor = await db.execute(
            """SELECT role, content, created_at FROM chat_messages
               WHERE session_id = ?
               ORDER BY created_at ASC""",
            (session_id,),
        )
        rows = await cursor.fetchall()
        return [
            ChatMessage(role=row[0], content=row[1], created_at=row[2])
            for row in rows
        ]
    finally:
        await db.close()


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """删除指定会话及其所有消息"""
    db = await get_db()
    try:
        await db.execute("DELETE FROM chat_messages WHERE session_id = ?", (session_id,))
        await db.execute("DELETE FROM chat_sessions WHERE id = ?", (session_id,))
        await db.commit()
        return {"status": "ok", "message": "会话已删除"}
    finally:
        await db.close()
