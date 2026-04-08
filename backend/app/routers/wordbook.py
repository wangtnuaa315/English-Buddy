"""
单词本 API
"""
from fastapi import APIRouter, HTTPException

from app.models.database import get_db
from app.models.schemas import WordBookItem, AddWordRequest
from app.services.dict_service import dict_service

router = APIRouter()


@router.get("/", response_model=list[WordBookItem])
async def get_word_book(grade: int = 0, category: str = ""):
    """获取单词本中的所有单词"""
    db = await get_db()
    try:
        query = "SELECT * FROM word_book"
        params = []
        conditions = []

        if grade > 0:
            conditions.append("grade = ?")
            params.append(grade)
        if category:
            conditions.append("category = ?")
            params.append(category)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY added_at DESC"

        cursor = await db.execute(query, params)
        rows = await cursor.fetchall()
        return [
            WordBookItem(
                id=row[0], word=row[1], phonetic=row[2], meaning=row[3],
                grade=row[4], category=row[5], mastery_level=row[6],
                review_count=row[7], added_at=row[8], last_reviewed=row[9],
            )
            for row in rows
        ]
    finally:
        await db.close()


@router.post("/add")
async def add_word(request: AddWordRequest):
    """添加单词到单词本"""
    db = await get_db()
    try:
        # 如果没有提供音标和释义，尝试从词库中获取
        phonetic = request.phonetic
        meaning = request.meaning
        grade = request.grade
        category = request.category

        if not phonetic or not meaning:
            detail = dict_service.lookup(request.word)
            if detail:
                phonetic = phonetic or detail.phonetic
                meaning = meaning or detail.meaning
                grade = grade or detail.grade
                category = category or detail.category

        await db.execute(
            """INSERT OR IGNORE INTO word_book 
               (word, phonetic, meaning, grade, category)
               VALUES (?, ?, ?, ?, ?)""",
            (request.word, phonetic, meaning, grade, category),
        )
        await db.commit()
        return {"status": "ok", "message": f"已添加 '{request.word}' 到单词本"}
    finally:
        await db.close()


@router.delete("/{word_id}")
async def remove_word(word_id: int):
    """从单词本中移除单词"""
    db = await get_db()
    try:
        await db.execute("DELETE FROM word_book WHERE id = ?", (word_id,))
        await db.commit()
        return {"status": "ok", "message": "已从单词本中移除"}
    finally:
        await db.close()


@router.put("/{word_id}/mastery")
async def update_mastery(word_id: int, level: int):
    """更新单词掌握度 (0-5)"""
    if not 0 <= level <= 5:
        raise HTTPException(status_code=400, detail="掌握度等级必须在 0-5 之间")

    db = await get_db()
    try:
        await db.execute(
            """UPDATE word_book 
               SET mastery_level = ?, last_reviewed = CURRENT_TIMESTAMP, 
                   review_count = review_count + 1
               WHERE id = ?""",
            (level, word_id),
        )
        await db.commit()
        return {"status": "ok"}
    finally:
        await db.close()


@router.get("/stats")
async def get_word_book_stats():
    """获取单词本学习统计"""
    db = await get_db()
    try:
        # 总词数
        cursor = await db.execute("SELECT COUNT(*) FROM word_book")
        total = (await cursor.fetchone())[0]

        # 已掌握（mastery_level >= 4）
        cursor = await db.execute("SELECT COUNT(*) FROM word_book WHERE mastery_level >= 4")
        mastered = (await cursor.fetchone())[0]

        # 今日学习数
        cursor = await db.execute(
            """SELECT COUNT(*) FROM learning_records 
               WHERE date(created_at) = date('now')"""
        )
        today_learned = (await cursor.fetchone())[0]

        return {
            "total_words": total,
            "mastered_words": mastered,
            "learning_words": total - mastered,
            "today_learned": today_learned,
            "mastery_rate": round(mastered / total * 100, 1) if total > 0 else 0,
        }
    finally:
        await db.close()
