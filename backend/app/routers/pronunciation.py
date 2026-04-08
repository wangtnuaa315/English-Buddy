"""
发音 & 评测 API
"""
from fastapi import APIRouter
from fastapi.responses import FileResponse

from app.models.schemas import TTSRequest
from app.services.tts_service import tts_service

router = APIRouter()


@router.post("/tts")
async def text_to_speech(request: TTSRequest):
    """
    文字转语音
    返回 MP3 音频文件
    """
    audio_path = await tts_service.generate(request.text, request.speed)
    return FileResponse(
        path=str(audio_path),
        media_type="audio/mpeg",
        filename=f"tts_{request.text[:20]}.mp3",
    )


@router.post("/tts/slow")
async def text_to_speech_slow(request: TTSRequest):
    """慢速发音（适合跟读练习）"""
    audio_path = await tts_service.generate_slow(request.text)
    return FileResponse(
        path=str(audio_path),
        media_type="audio/mpeg",
        filename=f"tts_slow_{request.text[:20]}.mp3",
    )


# TODO: Phase 3 实现
# @router.post("/evaluate")
# async def evaluate_pronunciation(audio: UploadFile, target_text: str):
#     """发音评测 — 需要 Whisper 集成"""
#     pass
