"""
词库查询 API
"""
from fastapi import APIRouter, HTTPException

from app.services.dict_service import dict_service
from app.models.schemas import WordDetail, WordSearchResponse

router = APIRouter()


@router.get("/lookup/{word}", response_model=WordDetail)
async def lookup_word(word: str):
    """查询单个单词的详细信息"""
    result = dict_service.lookup(word)
    if not result:
        raise HTTPException(status_code=404, detail=f"词库中未找到单词: {word}")
    return result


@router.get("/search", response_model=WordSearchResponse)
async def search_words(q: str, limit: int = 20):
    """模糊搜索单词（支持英文和中文释义搜索）"""
    results = dict_service.search(q, limit=limit)
    return WordSearchResponse(total=len(results), words=results)


@router.get("/grade/{grade}", response_model=WordSearchResponse)
async def get_words_by_grade(grade: int):
    """获取指定年级的所有单词"""
    results = dict_service.get_by_grade(grade)
    return WordSearchResponse(total=len(results), words=results)


@router.get("/category/{category}", response_model=WordSearchResponse)
async def get_words_by_category(category: str):
    """获取指定分类的所有单词"""
    results = dict_service.get_by_category(category)
    return WordSearchResponse(total=len(results), words=results)


@router.get("/grades")
async def get_available_grades():
    """获取所有可用年级列表"""
    return {"grades": dict_service.get_all_grades()}


@router.get("/categories")
async def get_available_categories():
    """获取所有分类列表"""
    return {"categories": dict_service.get_all_categories()}


@router.get("/random")
async def get_random_words(grade: int = 0, count: int = 10):
    """随机获取单词（用于练习和测试）"""
    words = dict_service.get_random_words(grade=grade, count=count)
    return {"words": words}


@router.get("/stats")
async def get_dictionary_stats():
    """获取词库统计信息"""
    return {
        "total_words": dict_service.total_words,
        "grades": dict_service.get_all_grades(),
        "categories": dict_service.get_all_categories(),
        "grade_counts": {
            grade: len(dict_service.get_by_grade(grade))
            for grade in dict_service.get_all_grades()
        },
    }
