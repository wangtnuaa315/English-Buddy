"""
TTS 发音服务
使用 edge-tts 生成高质量英语发音
"""
import hashlib
from pathlib import Path

import edge_tts

from app.config import TTS_VOICE, TTS_CACHE_DIR


class TTSService:
    """文字转语音服务"""

    def __init__(self, voice: str = TTS_VOICE, cache_dir: Path = TTS_CACHE_DIR):
        self.voice = voice
        self.cache_dir = cache_dir

    def _get_cache_path(self, text: str, speed: float) -> Path:
        """根据文本和速度生成缓存文件路径"""
        key = f"{text}_{speed}_{self.voice}"
        filename = hashlib.md5(key.encode()).hexdigest() + ".mp3"
        return self.cache_dir / filename

    async def generate(self, text: str, speed: float = 1.0) -> Path:
        """
        生成标准英语发音音频
        
        Args:
            text: 要朗读的英语文本
            speed: 朗读速度，1.0 为正常速度，0.5 为慢速
        
        Returns:
            音频文件路径 (MP3)
        """
        cache_path = self._get_cache_path(text, speed)

        # 命中缓存直接返回
        if cache_path.exists():
            return cache_path

        # 计算速度参数（edge-tts 格式）
        rate = f"{(speed - 1) * 100:+.0f}%"

        try:
            communicate = edge_tts.Communicate(text, self.voice, rate=rate)
            await communicate.save(str(cache_path))
            return cache_path
        except Exception as e:
            print(f"TTS 生成失败: {e}")
            raise

    async def generate_slow(self, text: str) -> Path:
        """生成慢速发音（适合跟读练习）"""
        return await self.generate(text, speed=0.7)

    async def generate_normal(self, text: str) -> Path:
        """生成正常速度发音"""
        return await self.generate(text, speed=1.0)


# 全局单例
tts_service = TTSService()
