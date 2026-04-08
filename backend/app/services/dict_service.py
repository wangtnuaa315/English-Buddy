"""
词库服务
自动加载 data/dictionary/ 目录下的所有词库 JSON 文件
"""
import json
from pathlib import Path

from app.config import DICTIONARY_DIR
from app.models.schemas import WordDetail, WordSentence


class DictionaryService:
    """英语词库查询服务"""

    def __init__(self):
        self._words: dict[str, WordDetail] = {}
        self._grades: dict[int, list[WordDetail]] = {}
        self._categories: dict[str, list[WordDetail]] = {}
        self._loaded = False

    def load(self):
        """加载所有词库文件"""
        if self._loaded:
            return

        for json_file in sorted(DICTIONARY_DIR.glob("grade*.json")):
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    data = json.load(f)

                grade = data.get("grade", 0)
                if grade not in self._grades:
                    self._grades[grade] = []

                for unit in data.get("units", []):
                    for word_data in unit.get("words", []):
                        # 构建 WordDetail 对象
                        sentences = [
                            WordSentence(**s) for s in word_data.get("sentences", [])
                        ]
                        word_detail = WordDetail(
                            word=word_data["word"],
                            phonetic=word_data.get("phonetic", ""),
                            meaning=word_data.get("meaning", ""),
                            part_of_speech=word_data.get("part_of_speech", ""),
                            category=word_data.get("category", ""),
                            grade=grade,
                            difficulty=word_data.get("difficulty", 1),
                            sentences=sentences,
                            pronunciation_tips=word_data.get("pronunciation_tips", ""),
                            common_mistakes=word_data.get("common_mistakes", []),
                        )

                        # 存储到各个索引中
                        self._words[word_data["word"].lower()] = word_detail
                        self._grades[grade].append(word_detail)

                        category = word_data.get("category", "其他")
                        if category not in self._categories:
                            self._categories[category] = []
                        self._categories[category].append(word_detail)

                print(f"[OK] Loaded dictionary: {json_file.name} ({len(data.get('units', []))} units)")

            except Exception as e:
                print(f"[WARN] Failed to load dictionary {json_file.name}: {e}")

        self._loaded = True
        print(f"[OK] Dictionary total: {len(self._words)} words")

    def lookup(self, word: str) -> WordDetail | None:
        """查询单个单词"""
        self.load()
        return self._words.get(word.lower())

    def search(self, query: str, limit: int = 20) -> list[WordDetail]:
        """模糊搜索单词"""
        self.load()
        query_lower = query.lower()
        results = []

        for word, detail in self._words.items():
            if query_lower in word or query_lower in detail.meaning:
                results.append(detail)
                if len(results) >= limit:
                    break

        return results

    def get_by_grade(self, grade: int) -> list[WordDetail]:
        """按年级获取单词列表"""
        self.load()
        return self._grades.get(grade, [])

    def get_by_category(self, category: str) -> list[WordDetail]:
        """按分类获取单词列表"""
        self.load()
        return self._categories.get(category, [])

    def get_all_grades(self) -> list[int]:
        """获取所有可用年级"""
        self.load()
        return sorted(self._grades.keys())

    def get_all_categories(self) -> list[str]:
        """获取所有分类"""
        self.load()
        return sorted(self._categories.keys())

    def get_random_words(self, grade: int = 0, count: int = 10) -> list[WordDetail]:
        """随机获取单词（用于练习）"""
        import random
        self.load()

        if grade > 0:
            pool = self._grades.get(grade, [])
        else:
            pool = list(self._words.values())

        return random.sample(pool, min(count, len(pool)))

    @property
    def total_words(self) -> int:
        """词库总单词数"""
        self.load()
        return len(self._words)


# 全局单例
dict_service = DictionaryService()
