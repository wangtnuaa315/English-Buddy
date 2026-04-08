"""
SQLite 数据库管理
使用 aiosqlite 进行异步操作
"""
import aiosqlite
from app.config import DATABASE_PATH

DATABASE_URL = str(DATABASE_PATH)


async def get_db() -> aiosqlite.Connection:
    """获取数据库连接"""
    db = await aiosqlite.connect(DATABASE_URL)
    db.row_factory = aiosqlite.Row
    return db


async def init_db():
    """初始化数据库表结构"""
    async with aiosqlite.connect(DATABASE_URL) as db:
        # 对话会话表
        await db.execute("""
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id TEXT PRIMARY KEY,
                title TEXT DEFAULT '新对话',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 对话消息表
        await db.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL REFERENCES chat_sessions(id),
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant', 'system')),
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 单词本
        await db.execute("""
            CREATE TABLE IF NOT EXISTS word_book (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL UNIQUE,
                phonetic TEXT,
                meaning TEXT,
                grade INTEGER,
                category TEXT,
                mastery_level INTEGER DEFAULT 0,
                review_count INTEGER DEFAULT 0,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_reviewed TIMESTAMP
            )
        """)

        # 学习记录
        await db.execute("""
            CREATE TABLE IF NOT EXISTS learning_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL,
                action TEXT NOT NULL CHECK(action IN ('pronunciation', 'quiz', 'review', 'lookup')),
                score INTEGER,
                details TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 发音评测记录
        await db.execute("""
            CREATE TABLE IF NOT EXISTS pronunciation_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target_text TEXT NOT NULL,
                recognized_text TEXT,
                score INTEGER,
                accuracy REAL,
                fluency REAL,
                completeness REAL,
                feedback TEXT,
                audio_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 创建索引
        await db.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_session
            ON chat_messages(session_id)
        """)
        await db.execute("""
            CREATE INDEX IF NOT EXISTS idx_learning_word
            ON learning_records(word)
        """)
        await db.execute("""
            CREATE INDEX IF NOT EXISTS idx_learning_date
            ON learning_records(created_at)
        """)

        await db.commit()
